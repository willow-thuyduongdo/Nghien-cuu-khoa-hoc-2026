# Xuất Word/PowerPoint sang PDF bằng Office trên máy. Dùng: powershell -File src/export_pdf.ps1 <file vào> <file pdf>
param([string]$In, [string]$Out)
$In = (Resolve-Path $In).Path
$Out = [IO.Path]::GetFullPath([IO.Path]::Combine((Get-Location).Path, $Out))
if ($In -like "*.docx") {
    $a = New-Object -ComObject Word.Application; $a.Visible = $false; $a.DisplayAlerts = 0
    $d = $a.Documents.Open($In, $false, $false)
    foreach ($t in $d.TablesOfContents) { $t.Update() }
    $d.Save(); $d.ExportAsFixedFormat($Out, 17); "$($d.ComputeStatistics(2)) trang"; $d.Close($false); $a.Quit()
} else {
    $a = New-Object -ComObject PowerPoint.Application
    $d = $a.Presentations.Open($In, $true, $false, $false); $d.SaveAs($Out, 32); "$($d.Slides.Count) slide"; $d.Close()
    if ($a.Presentations.Count -eq 0) { $a.Quit() }
}
