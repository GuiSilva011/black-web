using System;
using System.Diagnostics;
using System.Net;
using System.IO;
using System.Threading;
using System.Windows.Forms;

class BlackLauncher {
    const string Url = "http://127.0.0.1:8621/";
    static bool Ready() {
        try {
            var req = (HttpWebRequest)WebRequest.Create(Url);
            req.Proxy = null;
            req.Timeout = 800;
            using (var response = req.GetResponse())
            using (var reader = new StreamReader(response.GetResponseStream()))
                return reader.ReadToEnd().Contains("ps2web.js");
        } catch (WebException) { return false; }
    }
    [STAThread]
    static int Main(string[] args) {
        try {
            if (!Ready()) {
                var start = new ProcessStartInfo("wsl.exe", "-d Ubuntu-24.04 --cd /home/guilh/projects/black-web -- python3 scripts/serve.py build/web-black games/BLACK.iso 8621");
                start.UseShellExecute = false;
                start.CreateNoWindow = true;
                using (var server = Process.Start(start)) {
                    var timer = Stopwatch.StartNew();
                    while (!Ready()) {
                        if (server.HasExited || timer.Elapsed.TotalSeconds > 25)
                            throw new Exception("Nao foi possivel iniciar o servidor local na porta 8621.");
                        Thread.Sleep(200);
                    }
                }
            }
            Process.Start(new ProcessStartInfo(Url) { UseShellExecute = true });
            return 0;
        } catch (Exception error) {
            MessageBox.Show(error.Message, "BLACK");
            return 1;
        }
    }
}
