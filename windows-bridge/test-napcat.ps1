$secure = Read-Host "请输入 NapCat Token（输入时不会显示）" -AsSecureString
$ptr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($secure)
try {
    $token = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($ptr)
    $headers = @{ Authorization = "Bearer $token" }
    $result = Invoke-RestMethod -Uri "http://127.0.0.1:3000/get_login_info" -Method Post -Headers $headers -ContentType "application/json" -Body "{}"
    $result | ConvertTo-Json -Depth 8
} catch {
    Write-Host "NapCat 接口测试失败：" $_.Exception.Message -ForegroundColor Red
} finally {
    if ($ptr -ne [IntPtr]::Zero) { [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($ptr) }
    Remove-Variable token -ErrorAction SilentlyContinue
}
