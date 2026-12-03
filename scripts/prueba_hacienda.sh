#!/usr/bin/env bash
# Prueba de descarga de datos de inversión de Hacienda (Transparencia Presupuestaria, PEF, Cuenta Pública).
#
# Los sitios de Hacienda envían un certificado intermedio equivocado (R10 en lugar de YR2 de
# Let's Encrypt), por eso curl falla con "unable to verify the first certificate". Primero se
# prueba la descarga normal; si falla, se baja el intermedio que indica el propio certificado
# (campo CA Issuers), se comprueba con openssl que encadene a una raíz de confianza del sistema y
# se reintenta con ese paquete. La verificación TLS nunca se desactiva.
#
# Salida: prueba/hacienda/RESULTADO.md (se guarda en el repo) y prueba/hacienda/archivos/ (artefacto).
set -uo pipefail
OUT=prueba/hacienda; ARCH=$OUT/archivos; mkdir -p "$ARCH"
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/131 Safari/537.36"
SISTEMA=/etc/ssl/certs/ca-certificates.crt
PAQUETE=$OUT/paquete.pem
R=$OUT/RESULTADO.md

URLS=(
  "https://www.transparenciapresupuestaria.gob.mx/Datos-Abiertos"
  "https://www.transparenciapresupuestaria.gob.mx/Obra-Publica-Abierta"
  "https://www.transparenciapresupuestaria.gob.mx/work/models/PTP/DatosAbiertos/OPA/2021/proyectos_opa.csv"
  "https://www.transparenciapresupuestaria.gob.mx/work/models/PTP/DatosAbiertos/OPA/2025/proyectos_opa.csv"
  "https://www.transparenciapresupuestaria.gob.mx/work/models/PTP/DatosAbiertos/OPA/2026/proyectos_opa.csv"
  "https://www.ppef.hacienda.gob.mx/work/models/GYPPF25Q/PPEF2025/lurbgnma/docs/52/r52_t9g_pie.pdf"
  "https://www.cuentapublica.hacienda.gob.mx/work/models/CP/2022/tomo/VIII/Print.52T9G.04.INVAPECD.pdf"
)

intermedios() {  # baja la cadena de CA Issuers del certificado de $1 hasta 3 niveles, en PEM
  local host=$1 cert=$OUT/hoja.pem n=0 uri
  echo | timeout 30 openssl s_client -connect "$host:443" -servername "$host" 2>/dev/null | openssl x509 > "$cert" || return 1
  while [ $n -lt 3 ]; do
    uri=$(openssl x509 -in "$cert" -noout -ext authorityInfoAccess 2>/dev/null | sed -n 's/.*CA Issuers - URI:\(.*\)/\1/p' | head -1)
    [ -z "$uri" ] && break
    curl -sS -m 30 "$uri" -o $OUT/i.der || break
    openssl x509 -inform DER -in $OUT/i.der -out $OUT/i$n.pem 2>/dev/null || openssl x509 -in $OUT/i.der -out $OUT/i$n.pem || break
    echo "  - intermedio: $(openssl x509 -in $OUT/i$n.pem -noout -subject) ← $uri" >> "$R"
    cat $OUT/i$n.pem >> $OUT/intermedios.pem
    # si este certificado ya lo emite una raíz del sistema, la cadena está completa
    openssl verify -CAfile "$SISTEMA" $OUT/i$n.pem >/dev/null 2>&1 && break
    cert=$OUT/i$n.pem; n=$((n + 1))
  done
  # la hoja debe validar contra las raíces del sistema usando solo estos intermedios como no confiables
  openssl verify -CAfile "$SISTEMA" -untrusted $OUT/intermedios.pem "$OUT/hoja.pem" >> "$R" 2>&1
}

{
  echo "# Prueba de descarga de Hacienda desde GitHub Actions"
  echo; echo "- Fecha (UTC): $(date -u '+%Y-%m-%d %H:%M')"; echo
  echo "## 1. Descarga normal (verificación TLS estándar)"; echo
  echo '| URL | Resultado |'; echo '|---|---|'
} > "$R"
FALLA=0
for u in "${URLS[@]}"; do
  res=$(curl -sS -o /dev/null -m 60 -A "$UA" -w 'HTTP %{http_code}' "$u" 2>&1 | tail -1)
  echo "| $u | $res |" >> "$R"
  case "$res" in "HTTP 2"*) ;; *) FALLA=1 ;; esac
done

if [ $FALLA = 1 ]; then
  { echo; echo "## 2. Completar la cadena con el intermedio que indica el certificado"; echo; } >> "$R"
  : > $OUT/intermedios.pem
  for h in www.transparenciapresupuestaria.gob.mx www.ppef.hacienda.gob.mx; do
    echo "- $h" >> "$R"; intermedios "$h"
  done
  cat "$SISTEMA" $OUT/intermedios.pem > "$PAQUETE"
  CURL_CA=(--cacert "$PAQUETE")
else
  CURL_CA=()
fi

{ echo; echo "## 3. Descargas"; echo; echo '| URL | Resultado | Archivo |'; echo '|---|---|---|'; } >> "$R"
for u in "${URLS[@]}"; do
  f="$ARCH/$(basename "${u%%\?*}")"
  case "$u" in */Datos-Abiertos|*/Obra-Publica-Abierta) f="$f.html" ;; esac
  res=$(curl -sS -L -m 300 -A "$UA" "${CURL_CA[@]}" -o "$f" -w 'HTTP %{http_code} · %{size_download} B · %{content_type}' "$u" 2>&1 | tail -1)
  echo "| $u | $res | \`$(basename "$f")\` |" >> "$R"
done

{ echo; echo "## 4. Contenido"; } >> "$R"
for f in "$ARCH"/*.csv; do
  [ -s "$f" ] || continue
  { echo; echo "### $(basename "$f")"; echo; echo "- Filas: $(wc -l < "$f")"
    echo "- Columnas: \`$(head -1 "$f" | iconv -f latin1 -t utf-8 2>/dev/null | head -c 1500)\`"
    echo "- Filas de Pemex Exploración y Producción: $(iconv -f latin1 -t utf-8 "$f" 2>/dev/null | grep -ciE 'Pemex Exploraci|T9G')"
    echo; echo '```'; iconv -f latin1 -t utf-8 "$f" 2>/dev/null | grep -iE 'Pemex Exploraci|T9G' | head -3 | cut -c1-600; echo '```'
  } >> "$R"
done
for f in "$ARCH"/*.pdf; do
  [ -s "$f" ] || continue
  { echo; echo "### $(basename "$f")"; echo; echo "- $(pdfinfo "$f" 2>/dev/null | grep -E '^Pages' || echo '(no es PDF)')"
    echo; echo '```'; pdftotext -layout -l 2 "$f" - 2>/dev/null | grep -v '^\s*$' | head -40 | cut -c1-220; echo '```'
  } >> "$R"
done
for f in "$ARCH"/*.html; do
  [ -s "$f" ] || continue
  { echo; echo "### $(basename "$f"): ligas a archivos de datos"; echo
    grep -oiE 'href="[^"]+\.(csv|xlsx?|zip|json)"' "$f" | sed 's/href="//; s/"$//' | sort -u | head -80 | sed 's/^/- /'
    echo; echo "Ligas que mencionan inversión, PPI u OPA:"
    grep -oiE 'href="[^"]*(inversi|ppi|opa|proyecto)[^"]*"' "$f" | sed 's/href="//; s/"$//' | sort -u | head -40 | sed 's/^/- /'
  } >> "$R"
done
rm -f $OUT/*.der $OUT/*.pem
cat "$R"
