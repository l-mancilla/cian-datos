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

# etiqueta|URL. Las de años recientes siguen el patrón de las que sí existen (pueden no estar).
URLS=(
  "datos_abiertos.html|https://www.transparenciapresupuestaria.gob.mx/Datos-Abiertos"
  "obra_publica_abierta.html|https://www.transparenciapresupuestaria.gob.mx/Obra-Publica-Abierta"
  "opa_2021.csv|https://www.transparenciapresupuestaria.gob.mx/work/models/PTP/DatosAbiertos/OPA/2021/proyectos_opa.csv"
  "opa_2025.csv|https://www.transparenciapresupuestaria.gob.mx/work/models/PTP/DatosAbiertos/OPA/2025/proyectos_opa.csv"
  "pie_ppef2025_pep.pdf|https://www.ppef.hacienda.gob.mx/work/models/GYPPF25Q/PPEF2025/lurbgnma/docs/52/r52_t9g_pie.pdf"
  "pie_pef2021_pep.pdf|https://www.pef.hacienda.gob.mx/work/models/PEF2021/docs/52/r52_t9g_pie.pdf"
  "pie_pef2026_pep.pdf|https://www.pef.hacienda.gob.mx/work/models/PEF2026/docs/52/r52_t9g_pie.pdf"
  "cp2022_ppi_pep.pdf|https://www.cuentapublica.hacienda.gob.mx/work/models/CP/2022/tomo/VIII/Print.52T9G.04.INVAPECD.pdf"
  "cp2024_ppi_pep.pdf|https://www.cuentapublica.hacienda.gob.mx/work/models/CP/2024/tomo/VIII/Print.52T9G.04.INVAPECD.pdf"
  "cp2025_ppi_pep.pdf|https://www.cuentapublica.hacienda.gob.mx/work/models/CP/2025/tomo/VIII/Print.52T9G.04.INVAPECD.pdf"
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
for e in "${URLS[@]}"; do
  u=${e#*|}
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
for e in "${URLS[@]}"; do
  u=${e#*|}; f="$ARCH/${e%%|*}"
  res=$(curl -sS -L -m 300 -A "$UA" "${CURL_CA[@]}" -o "$f" -w 'HTTP %{http_code} · %{size_download} B · %{content_type}' "$u" 2>&1 | tail -1)
  case "$res" in "HTTP 200"*) ;; *) rm -f "$f" ;; esac   # no guardar páginas de error
  echo "| $u | $res | \`$(basename "$f")\` |" >> "$R"
done

{ echo; echo "## 4. Contenido"; } >> "$R"
for f in "$ARCH"/*.csv; do
  [ -s "$f" ] || continue
  # resumen sin las columnas de datos personales (nombre, correo y teléfono de quien administra el proyecto)
  python3 -I - "$f" >> "$R" <<'PY'
import csv, io, sys
from pathlib import Path
f = Path(sys.argv[1]); b = f.read_bytes()
try: t = b.decode("utf-8-sig")
except UnicodeDecodeError: t = b.decode("latin-1")
filas = list(csv.DictReader(io.StringIO(t)))
cols = list(filas[0].keys()) if filas else []
pers = [c for c in cols if c.endswith("_ADMIN")]
pep = [r for r in filas if r.get("ID_UR") == "T9G"]
mostrar = ["CVE_CARTERA", "NOMBRE_PPI", "DESCRIPCION_TIPO_PPI", "APROBADO", "MODIFICADO", "EJERCIDO", "AVANCE_FISICO", "COSTO_TOTAL_INVERSION", "CICLO", "ESTATUS_OPERACION"]
print(f"\n### {f.name}\n\n- Filas: {len(filas):,} · de Pemex Exploración y Producción (UR T9G): {len(pep)}")
print(f"- Columnas ({len(cols)}): `{', '.join(c for c in cols if c not in pers)}`; se omiten {len(pers)} columnas con datos de contacto de servidores públicos")
print("\n| " + " | ".join(mostrar) + " |\n|" + "---|" * len(mostrar))
for r in pep[:30]: print("| " + " | ".join((r.get(c) or "").replace("|", "/")[:60] for c in mostrar) + " |")
PY
done
for f in "$ARCH"/*.pdf; do
  [ -s "$f" ] || continue
  { echo; echo "### $(basename "$f")"; echo; echo "- $(pdfinfo "$f" 2>/dev/null | grep -E '^Pages' || echo '(no es PDF)')"
    mkdir -p fuentes/hacienda; cp "$f" fuentes/hacienda/; pdftotext -layout "$f" "fuentes/hacienda/${f##*/}.txt" 2>/dev/null
    echo "- PDF y texto: \`fuentes/hacienda/${f##*/}\`"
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
