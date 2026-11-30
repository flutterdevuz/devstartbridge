with open('web/app.js', 'r', encoding='utf-8') as f:
    text = f.read()

print("showSiteSmsNotification in app.js:", 'showSiteSmsNotification' in text)
print("autoFillOtpCode in app.js:", 'autoFillOtpCode' in text)
