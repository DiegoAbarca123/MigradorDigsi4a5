using System;
using System.ComponentModel;
using System.Diagnostics;
using System.IO;
using System.Windows.Forms;

internal static class AcademiaDigsi
{
    [STAThread]
    private static int Main()
    {
        string inicio = Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "academia", "index.html");
        if (!File.Exists(inicio))
        {
            MostrarError("Extrae todo el ZIP y abre Academia DIGSI.exe desde la carpeta extraída.");
            return 1;
        }

        try
        {
            Process.Start(new ProcessStartInfo(inicio) { UseShellExecute = true });
            return 0;
        }
        catch (Win32Exception)
        {
            MostrarError("Windows no pudo abrir la Academia. Abre academia\u005c\u005cindex.html con tu navegador.");
            return 1;
        }
    }

    private static void MostrarError(string mensaje)
    {
        MessageBox.Show(mensaje, "Academia DIGSI", MessageBoxButtons.OK, MessageBoxIcon.Error);
    }
}
