Option Explicit
Dim shell, args, cmd, i, arg, exitCode
Set shell = CreateObject("WScript.Shell")
Set args = WScript.Arguments
If args.Count < 1 Then WScript.Quit 2
cmd = "powershell.exe -NoProfile -NonInteractive -WindowStyle Hidden -ExecutionPolicy Bypass -File """ & Replace(args(0), """", """""") & """"
For i = 1 To args.Count - 1
    arg = args(i)
    If InStr(arg, " ") > 0 Or InStr(arg, vbTab) > 0 Then
        cmd = cmd & " """ & Replace(arg, """", """""") & """"
    Else
        cmd = cmd & " " & arg
    End If
Next
exitCode = shell.Run(cmd, 0, True)
WScript.Quit exitCode
