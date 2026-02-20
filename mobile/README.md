# Tuteur Mobile (Expo)

## Configuration API

Utiliser l'adresse IP locale de votre PC (pas `127.0.0.1`) :

Exemple:

```bash
set EXPO_PUBLIC_API_URL=http://192.168.1.50:8000/api
```

ou dans PowerShell:

```powershell
$env:EXPO_PUBLIC_API_URL="http://192.168.1.50:8000/api"
```

## Lancement

```bash
cd mobile
npm install
npx expo start
```

Scanner le QR avec Expo Go (Android/iPhone).
