# Laboratorio 1 — Bitácora de auditoría de la cadena de suministro

- **Autor/a:** Mateo Eduardo Rosas Chiang
- **Repositorio:** https://github.com/Mrosaschiang/reportaudit-lab
- **Sistema operativo y versión de Python usados:** Ubuntu 24.04, WSL2, Python 3.12.3.

> Completa cada sección en el momento en que la guía te lo pide, no al final.
> Una bitácora escrita "de memoria" al terminar no sirve como evidencia.

---

## Parte B — Auditoría manual (antes de usar ninguna herramienta)

| # | Función | Línea | Qué sospechas | Dato de entrada (*source*) | Destino peligroso (*sink*) |
|---|---|---|---|---|---|
| 1 | buscar_reportes_cliente | 41-42 | Inyección SQL | Parámetro cliente | cursor.execute |
| 2 | convertir_a_pdf | 50-51 | Inyección de comandos | Parámetro archivo | os.system |
| 3 | cargar_configuracion | 33 | YAML inseguro | config.yaml | yaml.load |
| 4 | hash_password_legacy | 57 | MD5 sin sal | password | hashlib.md5 |
| 5 | Configuración global | 21-22 | Secretos expuestos | Código fuente | Credenciales |

**Impacto en el negocio:** para cada sospecha, explica en una frase qué
consecuencia tendría para ReportAudit y sus clientes si fuera real (qué datos,
qué sistema o qué credencial quedarían expuestos).

---

## Matriz de detección (se completa a lo largo del laboratorio)

Marca ✓ (lo detectó, anota la regla) o ✗ (no lo detectó) en cada columna cuando
llegues a la parte correspondiente.

| Hallazgo | Manual (B) | SonarQube for IDE sin conexión (D) | SonarQube for IDE en Connected Mode (E) | SonarQube Cloud (F) | CodeQL (F) | Semgrep (G) | Trivy (K) |
|---|---|---|---|---|---|---|---|
| H1 Inyección SQL | ✓ | ✗ | Pendiente | N/V | N/V | ✗ | n/a |
| H2 Inyección de comandos | ✓ | ✗ | Pendiente | N/V | N/V | ✗ | n/a |
| H3 YAML inseguro | ✓ | ✗ | Pendiente | N/V | N/V | ✓ yaml.load | n/a |
| H4 MD5 | ✓ | ✓ S4790 | Pendiente | N/V | N/V | ✓ MD5 | n/a |
| H5 Clave API | ✓ | ✗ | Pendiente | N/V | N/V | ✗ | Pendiente |
| H6 Contraseña SMTP | ✓ | ✓ S2068 | Pendiente | N/V | N/V | ✗ | Pendiente |

**Conclusión de la matriz** (Parte K): ¿alguna herramienta lo detectó todo? ¿Qué
te dice eso sobre depender de una sola herramienta?

---

## Parte J — SBOM: el iceberg medido

| Dato | Valor |
|---|---|
| Dependencias directas (`requirements.in`) | 2: Flask y PyYAML |
| Componentes Python en el SBOM | 9 |
| Otros componentes que aparezcan en el SBOM (si los hay) y de dónde salen | 4 acciones de GitHub |
| Formato y versión de especificación del SBOM | CycloneDX 1.7 |

---

## Parte J — Triage de vulnerabilidades de dependencias (Grype)

| Paquete | Versión | ¿Directa o transitiva? (usa `# via`) | CVE / GHSA | Severidad | Corregida en | ¿Explotable en ReportAudit? ¿Por qué? | Decisión |
|---|---|---|---|---|---|---|---|
|  |  |  |  |  |  |  |  |

**Comparación con Dependabot** (Parte H): ¿las alertas coinciden con Grype? Explica
cualquier diferencia.

**Documento VEX:** copia `plantillas/reportaudit.openvex.json` a
`docs/evidencias/`, rellénalo, enlázalo aquí y resume en una frase la
justificación.

---

## Parte L y M — Antes y después

| Medida | Antes | Después |
|---|---|---|
| Hallazgos de Semgrep en `app/` | 3 | 0 bloqueantes |
| Alertas abiertas de CodeQL (Security → Code scanning) |  |  |
| Vulnerabilidades en SonarQube Cloud (rama main) |  |  |
| Security Hotspots por revisar en SonarQube Cloud |  |  |
| Vulnerabilidades de Grype sobre el SBOM | No disponible | No disponible |
| Alertas abiertas de Dependabot | 13 | 13 en la última consulta; dependencias parcheadas |

---

## Preguntas de comprobación (Sección 7 de la guía)

1. Windows aloja el entorno anfitrión y VS Code. Ubuntu ejecuta Python, Git y las herramientas Linux. GitHub almacena el repositorio y ejecuta CI.
2. Flask es directa y Werkzeug transitiva, porque Flask depende de ella. El SBOM permite inventariar ambas.
3. Un source es una entrada y un sink una operación sensible. El parámetro cliente llega desde request.args hasta cursor.execute.
4. El apóstrofo rompía la cadena SQL concatenada. La parametrización separa los datos de las instrucciones SQL.
5. Semgrep bloquea commits inseguros localmente. No basta porque los hooks locales pueden omitirse y tienen cobertura limitada.
6. Las herramientas tienen reglas y capacidades diferentes. Semgrep detectó YAML y MD5, mientras que el IDE señaló MD5 y la contraseña.
7. SAST analiza el código propio; SCA analiza dependencias. Corregir una categoría no resuelve automáticamente la otra.
8. Eliminar un secreto del código no lo invalida. Si es real, debe revocarse y rotarse.
9. VEX documenta si una vulnerabilidad afecta al producto y justifica la decisión. No se completó el VEX por los fallos de Grype.
10. El instalador comprueba SHA-256. Esto verifica integridad respecto a la referencia, pero no garantiza que el proveedor o el binario sean confiables.
11. Git conserva versiones anteriores. Retirar secretos del código actual no los elimina del historial. Gitleaks queda pendiente; la rotación es necesaria si son reales.
12. El ratchet consiste en corregir primero la deuda existente y después impedir nuevas vulnerabilidades mediante controles obligatorios.
13. Dependabot informa de vulnerabilidades; un check obligatorio puede impedir fusionar código que incumple la política.
14. Una atestación permite comprobar procedencia e identidad del proceso de construcción. SHA-256 verifica integridad, no procedencia. No se generó la atestación.
15. El canal privado permite comunicar vulnerabilidades sin exponerlas públicamente. SECURITY.md documenta el procedimiento.
16. Maintained mide señales de mantenimiento. Una puntuación baja requiere contexto y no demuestra por sí sola una vulnerabilidad. Scorecard pendiente.
17. Existen evidencias de SAST, pruebas, revisiones y SBOM. Faltan el expediente CRA completo, la publicación firmada y los escaneos pendientes. La comparación específica con B5 queda pendiente.

### Auditoría manual — cinco hallazgos

| # | Función | Línea | Qué sospechas | Source | Sink |
|---|---|---:|---|---|---|
| 1 | buscar_reportes_cliente | 41-42 | Inyección SQL por concatenación | request.args.get("cliente") en servicio.py:41 | cursor.execute(query) |
| 2 | convertir_a_pdf | 50-51 | Inyección de comandos mediante shell | request.args.get("archivo") en servicio.py:53 | os.system(comando) |
| 3 | cargar_configuracion | 33 | Deserialización YAML insegura | Archivo config.yaml | yaml.load con yaml.Loader |
| 4 | hash_password_legacy | 57 | Uso de MD5 sin sal | Parámetro password | hashlib.md5() |
| 5 | Configuración global | 21-22 | Credenciales hardcodeadas | Constantes del código fuente | Credenciales expuestas en el repositorio |

### Impacto para el negocio

1. SQL: acceso o modificación no autorizada de información de clientes.
2. Comandos: ejecución de órdenes arbitrarias en el servidor.
3. YAML: posible ejecución de código si un atacante controla el archivo YAML.
4. MD5: facilita ataques de diccionario y fuerza bruta contra contraseñas.
5. Secretos: posible acceso no autorizado a servicios externos.

### Prueba de inyección SQL

Se utiliza el cliente o'brien_ltd para comprobar el comportamiento de la consulta. El apóstrofo rompe la consulta SQL construida mediante concatenación y provoca un error de SQLite.

### Clasificación

- SAST: SQL, comandos, YAML y MD5.
- Secreto expuesto: credenciales hardcodeadas.
- SCA: se analizará posteriormente mediante herramientas de dependencias.

## Backlog del laboratorio (Issues)

| Issue | Título | PR o evidencia de cierre |
|---|---|---|
| #1 | Adopt an international pull request template | Cerrado |
| #2 | Run SAST (SonarQube Cloud and CodeQL) on every pull request | Cerrado |
| #3 | Block insecure commits with a Semgrep pre-commit hook | Cerrado |
| #4 | Enable Dependabot alerts and security updates | Abierto |
| #5 | Remediate the findings of the security audit | Cerrado |
| #6 | Upgrade the vulnerable dependencies | Abierto |
| #7 | Publish the audit log and the before/after evidence | Abierto |
| #8 | Detect ReportAudit credentials in the whole Git history | Abierto |
| #9 | Make SCA and secret scanning required checks on main | Abierto |
| #10 | Publish a security policy and a private vulnerability reporting channel | Abierto |
| #11 | Release v1.0.0 with an SBOM and signed provenance | Abierto |
| #12 | Measure supply-chain maturity with OpenSSF Scorecard | Abierto |
| #13 | Build the CRA evidence index | Abierto |


## Resultados finales y limitaciones

- PR #21: corrección de las cinco categorías de problemas de seguridad.
- PR #20: actualización de dependencias mediante Dependabot.
- Flask: 3.0.0 a 3.1.3.
- Jinja2: 3.1.2 a 3.1.6.
- Werkzeug: 3.0.1 a 3.1.9.
- Pruebas automatizadas: 11 de 11 superadas.
- Cobertura del módulo corregido: 100%.
- Cobertura global: 61%.
- SBOM inicial: 13 componentes.
- SBOM final: 15 componentes.
- Quality Gate del PR de correcciones superado.
- Grype: fallos recurrentes de entrada/salida en WSL durante la descarga de la base de datos. No se obtuvo un análisis válido.
- Trivy, VEX, Connected Mode y partes O-T pendientes.
- La conversión real a PDF no se verificó por ausencia de wkhtmltopdf.
- N/V significa resultado no verificado.

## Evidencias

- [SBOM antes](evidencias/sbom-antes.cyclonedx.json)
- [SBOM después](evidencias/sbom-despues.cyclonedx.json)
- [Semgrep antes](evidencias/semgrep-antes.txt)
- [Commit bloqueado](evidencias/semgrep-commit-bloqueado.txt)
- [Semgrep después](evidencias/semgrep-despues.txt)
- [Pruebas finales](evidencias/pruebas-finales.txt)
