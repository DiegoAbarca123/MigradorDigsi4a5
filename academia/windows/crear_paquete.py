"""Compila y empaqueta la Academia DIGSI para Windows."""

import os
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile


def main() -> None:
    academia = Path(__file__).resolve().parents[1]
    distribucion = academia.parent / "distribucion"
    compilador = Path(os.environ["WINDIR"]) / "Microsoft.NET/Framework/v4.0.30319/csc.exe"
    if not compilador.is_file():
        raise SystemExit("Se necesita el compilador de .NET Framework (csc.exe).")

    distribucion.mkdir(exist_ok=True)
    with TemporaryDirectory(prefix="academia-digsi-", dir=distribucion) as temporal:
        ejecutable = Path(temporal) / "Academia DIGSI.exe"
        subprocess.run(
            [
                str(compilador), "/nologo", "/target:winexe", "/platform:anycpu",
                "/codepage:65001", "/reference:System.Windows.Forms.dll",
                f"/out:{ejecutable}", str(academia / "windows/AcademiaDigsi.cs"),
            ],
            check=True,
        )
        paquete = distribucion / "Academia-DIGSI-Windows.zip"
        archivos = (
            "index.html", "estilos.css", "app.js", "contenido.js",
            "manual.js", "inventarios.js", "taller-planos.js", "guia-revision.js",
            "perfiles-revision.js", "lectura-revision.js", "lectura-printout.js", "diccionario-s5.js", "sugerir-ruta.js", "recorrido-revision.js", "recorrido.js", "equivalencias-d4-d5.js", "equivalencias.js", "calculo-diferencial.js", "pruebas.js", "revision-archivos.js",
            "contenido-principiantes.js", "manuales.js", "referencias-manual.js",
            "capturas.js", "visor-manual.js", "validacion.js", "asistente-validacion.js", "ejemplo-validacion.js",
            "vendor/pdfjs/pdf.min.js", "vendor/pdfjs/pdf.worker.min.js", "vendor/pdfjs/LICENSE",
        )
        # La carpeta academia/capturas/ (capturas propias) y los PDF de Siemens no se empaquetan.
        with ZipFile(paquete, "w", compression=ZIP_DEFLATED) as zip_academia:
            zip_academia.write(ejecutable, ejecutable.name)
            for archivo in archivos:
                zip_academia.write(academia / archivo, f"academia/{archivo}")
        print(paquete)


if __name__ == "__main__":
    main()
