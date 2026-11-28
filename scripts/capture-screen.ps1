<#
Full-screen capture of the real Windows desktop (primary screen, 1920x1080), used by the Phase 05 browser tests in
desktop mode (./scripts/browser.ps1 test -Desktop) and by the report-evidence screenshots of other phases (terminal and
report windows). Nothing is edited after capture.

  powershell -NoProfile -File scripts/capture-screen.ps1 -Path out/browser/screenshots/x.png -Title "Weblate"

Privacy guard: the target window (title containing -Title, process -Process) is brought to the front and sized to
the whole screen above the taskbar first, with square corners and no border, and the capture is refused (exit code 2) if any other window is in the foreground, so no other application or personal
content can end up in the evidence.
#>
param([Parameter(Mandatory)][string]$Path, [string]$Title = 'Weblate', [string[]]$Process = @('msedge'))
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing, System.Windows.Forms
Add-Type @'
using System; using System.Runtime.InteropServices; using System.Text;
public static class Win {
  [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
  [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int cmd);
  [DllImport("user32.dll")] public static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
  [DllImport("user32.dll")] public static extern void keybd_event(byte vk, byte scan, uint flags, UIntPtr extra);
  [DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr h, IntPtr after, int x, int y, int cx, int cy, uint flags);
  [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y);
  [StructLayout(LayoutKind.Sequential)] public struct RECT { public int Left, Top, Right, Bottom; }
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  [DllImport("dwmapi.dll")] public static extern int DwmGetWindowAttribute(IntPtr h, int attr, out RECT r, int size);
  [DllImport("dwmapi.dll")] public static extern int DwmSetWindowAttribute(IntPtr h, int attr, ref uint v, int size);
  public static string TitleOf(IntPtr h) { var s = new StringBuilder(512); GetWindowText(h, s, 512); return s.ToString(); }
}
'@
[Win]::SetProcessDPIAware() | Out-Null

function Get-Foreground {
    $h = [Win]::GetForegroundWindow(); $procId = 0; [Win]::GetWindowThreadProcessId($h, [ref]$procId) | Out-Null
    $name = try { (Get-Process -Id $procId).ProcessName } catch { '' }
    [pscustomobject]@{ Handle = $h; Title = [Win]::TitleOf($h); Process = $name }
}

$target = Get-Process -Name $Process -ErrorAction SilentlyContinue | Where-Object { $_.MainWindowHandle -ne 0 -and $_.MainWindowTitle.Contains($Title) } | Select-Object -First 1
if ($target) {
    # The browser window covers the whole screen, above the taskbar: the capture shows the browser (tab and
    # address bar) and nothing of the desktop, the taskbar or other applications.
    $screen = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
    [Win]::ShowWindow($target.MainWindowHandle, 9) | Out-Null          # SW_RESTORE (a maximized window stops at the taskbar)
    # Windows 11 rounds the corners of a non-maximized window and draws a 1-pixel border; turn both off for this one
    # window only (DWMWA_WINDOW_CORNER_PREFERENCE = 33 -> DWMWCP_DONOTROUND; DWMWA_BORDER_COLOR = 34 -> DWMWA_COLOR_NONE),
    # so the capture is a square full screen with nothing of the desktop at the corners
    $noRound = [uint32]1; $noBorder = [uint32]4294967294
    [Win]::DwmSetWindowAttribute($target.MainWindowHandle, 33, [ref]$noRound, 4) | Out-Null
    [Win]::DwmSetWindowAttribute($target.MainWindowHandle, 34, [ref]$noBorder, 4) | Out-Null
    [Win]::SetWindowPos($target.MainWindowHandle, [IntPtr](-1), $screen.X, $screen.Y, $screen.Width, $screen.Height, 0x0040) | Out-Null  # HWND_TOPMOST, SWP_SHOWWINDOW
    # Windows draws invisible resize borders around a window: enlarge it by their width so the visible frame fills
    # the screen exactly (DWMWA_EXTENDED_FRAME_BOUNDS = 9)
    $outer = New-Object Win+RECT; $frame = New-Object Win+RECT
    [Win]::GetWindowRect($target.MainWindowHandle, [ref]$outer) | Out-Null
    [Win]::DwmGetWindowAttribute($target.MainWindowHandle, 9, [ref]$frame, 16) | Out-Null
    $l = $frame.Left - $outer.Left; $t = $frame.Top - $outer.Top; $r = $outer.Right - $frame.Right; $b = $outer.Bottom - $frame.Bottom
    # one extra pixel on every side: with the border turned off, its 1-pixel strip is transparent but still counted
    # in the frame, so without the overlap the desktop shows through along one edge
    [Win]::SetWindowPos($target.MainWindowHandle, [IntPtr](-1), $screen.X - $l - 1, $screen.Y - $t - 1, $screen.Width + $l + $r + 2, $screen.Height + $t + $b + 2, 0x0040) | Out-Null
    # move the (real) mouse pointer to the page's scroll bar so no link hover or tooltip shows in the capture
    [Win]::SetCursorPos($screen.Right - 3, [int]($screen.Height * 0.6)) | Out-Null
    Start-Sleep -Milliseconds 1500                                     # let the page finish its layout at the new size
    [Win]::keybd_event(0x12, 0, 0, [UIntPtr]::Zero)                    # ALT down/up: allows SetForegroundWindow
    [Win]::keybd_event(0x12, 0, 2, [UIntPtr]::Zero)
    [Win]::SetForegroundWindow($target.MainWindowHandle) | Out-Null
    Start-Sleep -Milliseconds 400                                      # short: a longer wait shows the browser's Alt tooltip
}
$fg = Get-Foreground
if ($Process -notcontains $fg.Process -or -not $fg.Title.Contains($Title)) {
    Write-Error "capture refused: the foreground window is '$($fg.Process)' ('$($fg.Title)'), not the expected window"
    exit 2
}
$bounds = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
$bitmap = New-Object System.Drawing.Bitmap $bounds.Width, $bounds.Height
$graphics = [System.Drawing.Graphics]::FromImage($bitmap)
$graphics.CopyFromScreen($bounds.Location, [System.Drawing.Point]::Empty, $bounds.Size)
New-Item -ItemType Directory -Force (Split-Path $Path) | Out-Null
$bitmap.Save($Path, [System.Drawing.Imaging.ImageFormat]::Png)
$graphics.Dispose(); $bitmap.Dispose()
"captured $($bounds.Width)x$($bounds.Height): $Path"
