#!/usr/bin/env python3
from pathlib import Path

DOCS = Path("/private/tmp/claude-501/s/053463410344/scratchpad/ipsw_research/wiki/docs")

FIXES = [
    ("paper/11-6-2-los-kexts-de-hardware-detras-de-esos-entitlements-por-primera-vez-con-eviden.md",
     "### 3.19 La tabla `IOExternalMethodDispatch` de `AppleDieTempControllerUserClient`: primera vez que se confirma con handlers reales de datos, no solo flags de capacidad",
     "### 3.19 La tabla `IOExternalMethodDispatch` de `AppleDieTempControllerUserClient`: confirmada con handlers reales de datos, no solo flags de capacidad"),
    ("paper/sec3/sec3-020-3-15-primer-reversing-de-codigo-real-de-amfi-y-sandbox-hasta-ahora-sol.md",
     "### 3.15 Primer reversing de código real de AMFI y sandbox (hasta ahora solo analizados por string)",
     "### 3.15 Reversing de código real de AMFI y sandbox (previamente solo analizados por string)"),
    ("paper/sec3/sec3-023-3-18-com-apple-kec-corecrypto-analizado-directamente-por-primera-vez-n.md",
     "### 3.18 `com.apple.kec.corecrypto`, analizado directamente por primera vez — no solo como destino de llamadas externas",
     "### 3.18 `com.apple.kec.corecrypto`, analizado directamente — no solo como destino de llamadas externas"),
    ("paper/sec3/sec3-027-3-23-fairplay-lskd-los-binarios-mas-silenciosos-de-toda-la-sesion-y-un.md",
     "### 3.23 FairPlay/LSKD: los binarios con menos huella de logging del catálogo, y una tabla de dispatch real que resulta ser pura delegación",
     "### 3.23 FairPlay/LSKD: tabla de dispatch real que resulta ser pura delegación"),
    ("paper/sec3/sec3-028-3-24-la-interfaz-apsep-applesepmanager-applesepkeystore-applecredentia.md",
     "### 3.24 La interfaz AP↔SEP: `AppleSEPManager`, `AppleSEPKeyStore`, `AppleCredentialManager` — y USB Restricted Mode confirmado por primera vez en este dispositivo",
     "### 3.24 La interfaz AP↔SEP: `AppleSEPManager`, `AppleSEPKeyStore`, `AppleCredentialManager` — y USB Restricted Mode confirmado en este dispositivo"),
    ("paper/sec3/sec3-031-3-27-apfs-kext-y-encryptedblockstorage-se-cierra-la-cadena-de-cifrado-.md",
     "### 3.27 `apfs.kext` y `EncryptedBlockStorage`: se cierra la cadena de cifrado de almacenamiento en reposo",
     "### 3.27 `apfs.kext` y `EncryptedBlockStorage`: cadena de cifrado de almacenamiento en reposo"),
    ("paper/sec3/sec3-026-3-22-applebcmwlancore-el-kext-mas-grande-del-catalogo-auditado-por-mue.md",
     '### 3.22 `AppleBCMWLANCore`: el kext más grande del catálogo, auditado por muestra — y el string "WTF" por fin con dueño confirmado',
     '### 3.22 `AppleBCMWLANCore`: auditado por muestra — el string "WTF" con dueño confirmado'),
    ("paper/sec3/sec3-050-3-46-apples8000aes-cierra-el-circulo-de-3-21-la-subclase-real-del-acel.md",
     "### 3.46 `AppleS8000AES` cierra el círculo de [§3.21](../sec3/sec3-025-3-21-iocryptoacceleratorfamily-aceleracion-criptografica-por-hardware-.md): la subclase real del acelerador AES encontrada",
     "### 3.46 `AppleS8000AES`: la subclase real del acelerador AES de [§3.21](../sec3/sec3-025-3-21-iocryptoacceleratorfamily-aceleracion-criptografica-por-hardware-.md)"),
    ("paper/sec83/sec83-014-3-52-15-applehdqgasgaugecontrol-primitivas-de-bus-decompiladas-candida.md",
     "### 3.52.15 `AppleHDQGasGaugeControl`: primitivas de bus decompiladas, candidato de tamaño fijo sin confirmar — límite de herramienta documentado honestamente",
     "### 3.52.15 `AppleHDQGasGaugeControl`: primitivas de bus decompiladas, candidato de tamaño fijo sin confirmar — límite de herramienta documentado"),
    ("blog/04-entornos-de-arranque-que-no-existian-en-2017.md",
     "### el SEP: primer contacto real, y el mismo muro",
     "### el SEP: mismo límite que iBoot, confirmado por código"),
    ("blog/06-appleimage4-la-clase-iokit-que-si-es-y-lo-que-hay-dentro.md",
     "### el memcpy compartido, por fin confirmado de verdad",
     "### el memcpy compartido, confirmado por código"),
    ("blog/06-appleimage4-la-clase-iokit-que-si-es-y-lo-que-hay-dentro.md",
     "### lo que se intentó y no salió, dicho sin rodeos",
     "### lo que se intentó y no salió"),
]

# #9 (sec3-030, ApNonce) and #12 (sec3-047, IOAVDisplay) and #10 (sec83-013, KDIURL)
# need to be verified/applied separately below since their exact current text
# must be grep-confirmed first (backtick-heavy, long lines).

def main():
    for rel, old, new in FIXES:
        p = DOCS / rel
        text = p.read_text(encoding="utf-8")
        if old not in text:
            print(f"MISS: {rel}\n  looking for: {old}")
            continue
        text = text.replace(old, new, 1)
        p.write_text(text, encoding="utf-8")
        print(f"OK: {rel}")

if __name__ == "__main__":
    main()
