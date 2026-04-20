# 🧪 Tests Manuels API SecureSign

## Prérequis
- L'application doit être en cours d'exécution: `python app.py`
- L'URL base: `http://localhost:5000/api`

---

## 1. TESTS CLIENTS

### 1.1 Créer un client

**PowerShell:**
```powershell
$body = @{
    first_name = "Jean"
    last_name = "Dupont"
    email = "jean@example.com"
    cin = "FR123456"
} | ConvertTo-Json

$response = Invoke-WebRequest -Uri "http://localhost:5000/api/clients" `
    -Method POST `
    -Headers @{"Content-Type"="application/json"} `
    -Body $body

$response.Content | ConvertFrom-Json | ConvertTo-Json -Depth 10
```

**Réponse esperée:**
```json
{
  "success": true,
  "client_id": "a1b2c3d4",
  "message": "Client Jean Dupont enrôlé avec succès"
}
```

### 1.2 Lister tous les clients

**PowerShell:**
```powershell
Invoke-WebRequest -Uri "http://localhost:5000/api/clients" `
    -Method GET | ForEach-Object { $_.Content | ConvertFrom-Json } | ConvertTo-Json
```

### 1.3 Récupérer un client spécifique

**PowerShell:**
```powershell
$clientId = "a1b2c3d4"  # Remplacer avec ID réel

Invoke-WebRequest -Uri "http://localhost:5000/api/clients/$clientId" `
    -Method GET | ForEach-Object { $_.Content | ConvertFrom-Json } | ConvertTo-Json -Depth 10
```

---

## 2. TESTS SIGNATURES

### 2.1 Ajouter une signature de référence

**PowerShell:**
```powershell
$clientId = "a1b2c3d4"  # Remplacer avec ID réel
$imagePath = "C:\chemin\vers\signature.png"

$form = @{
    signature = Get-Item -Path $imagePath
}

Invoke-WebRequest -Uri "http://localhost:5000/api/clients/$clientId/signatures" `
    -Method POST `
    -Form $form | ForEach-Object { $_.Content | ConvertFrom-Json } | ConvertTo-Json
```

**Réponse esperée:**
```json
{
  "success": true,
  "message": "Signature de référence ajoutée",
  "signature_id": "20260418_103000"
}
```

---

## 3. TESTS VÉRIFICATION

### 3.1 Vérifier une signature

**PowerShell:**
```powershell
$clientId = "a1b2c3d4"  # Remplacer avec ID réel
$testImagePath = "C:\chemin\vers\test_signature.png"

$form = @{
    client_id = $clientId
    signature = Get-Item -Path $testImagePath
}

$response = Invoke-WebRequest -Uri "http://localhost:5000/api/verify" `
    -Method POST `
    -Form $form

$response.Content | ConvertFrom-Json | ConvertTo-Json -Depth 10
```

**Réponse esperée (Authentique):**
```json
{
  "success": true,
  "verdict": "AUTHENTIQUE",
  "score": 0.8956,
  "threshold": 0.75,
  "authenticated": true,
  "score_min": 0.8234,
  "score_max": 0.9456,
  "num_comparisons": 3
}
```

**Réponse esperée (Forgée):**
```json
{
  "success": true,
  "verdict": "FORGÉE",
  "score": 0.5234,
  "threshold": 0.75,
  "authenticated": false,
  "score_min": 0.4123,
  "score_max": 0.6345,
  "num_comparisons": 3
}
```

---

## 4. TESTS STATISTIQUES

### 4.1 Récupérer les statistiques

**PowerShell:**
```powershell
Invoke-WebRequest -Uri "http://localhost:5000/api/statistics" `
    -Method GET | ForEach-Object { $_.Content | ConvertFrom-Json } | ConvertTo-Json
```

**Réponse esperée:**
```json
{
  "success": true,
  "statistics": {
    "total_clients": 5,
    "active_clients": 5,
    "total_signatures": 15,
    "total_verifications": 42
  }
}
```

---

## 5. TESTS SUPPRESSIONS

### 5.1 Supprimer un client

**PowerShell:**
```powershell
$clientId = "a1b2c3d4"  # Remplacer avec ID réel

Invoke-WebRequest -Uri "http://localhost:5000/api/clients/$clientId" `
    -Method DELETE | ForEach-Object { $_.Content | ConvertFrom-Json } | ConvertTo-Json
```

**Réponse esperée:**
```json
{
  "success": true,
  "message": "Client a1b2c3d4 supprimé"
}
```

---

## 6. SCRIPT TEST COMPLET

**test_api.ps1:**
```powershell
# Configuration
$baseUrl = "http://localhost:5000/api"

function Test-API {
    Write-Host "`n╔════════════════════════════════════════╗" -ForegroundColor Cyan
    Write-Host "  🧪 TESTS API SECURESIGN" -ForegroundColor Cyan
    Write-Host "╚════════════════════════════════════════╝`n" -ForegroundColor Cyan
    
    # 1. Créer un client
    Write-Host "1️⃣  Création d'un client..." -ForegroundColor Yellow
    $clientBody = @{
        first_name = "Test"
        last_name = "Client"
        email = "test@example.com"
        cin = "TEST123"
    } | ConvertTo-Json
    
    $clientResp = Invoke-WebRequest -Uri "$baseUrl/clients" `
        -Method POST `
        -Headers @{"Content-Type"="application/json"} `
        -Body $clientBody
    
    $clientData = $clientResp.Content | ConvertFrom-Json
    $clientId = $clientData.client_id
    
    if ($clientData.success) {
        Write-Host "✅ Client créé: $clientId" -ForegroundColor Green
    } else {
        Write-Host "❌ Erreur création client" -ForegroundColor Red
        return
    }
    
    # 2. Lister clients
    Write-Host "`n2️⃣  Liste des clients..." -ForegroundColor Yellow
    $listResp = Invoke-WebRequest -Uri "$baseUrl/clients" -Method GET
    $listData = $listResp.Content | ConvertFrom-Json
    Write-Host "✅ Total clients: $($listData.total)" -ForegroundColor Green
    
    # 3. Récupérer client
    Write-Host "`n3️⃣  Détails du client..." -ForegroundColor Yellow
    $detailResp = Invoke-WebRequest -Uri "$baseUrl/clients/$clientId" -Method GET
    $detailData = $detailResp.Content | ConvertFrom-Json
    
    if ($detailData.success) {
        Write-Host "✅ Détails récupérés" -ForegroundColor Green
        Write-Host "   - Nom: $($detailData.client.first_name) $($detailData.client.last_name)"
        Write-Host "   - Email: $($detailData.client.email)"
    }
    
    # 4. Statistiques
    Write-Host "`n4️⃣  Statistiques système..." -ForegroundColor Yellow
    $statsResp = Invoke-WebRequest -Uri "$baseUrl/statistics" -Method GET
    $statsData = $statsResp.Content | ConvertFrom-Json
    
    if ($statsData.success) {
        Write-Host "✅ Statistiques:" -ForegroundColor Green
        Write-Host "   - Clients actifs: $($statsData.statistics.active_clients)"
        Write-Host "   - Total vérifications: $($statsData.statistics.total_verifications)"
    }
    
    Write-Host "`n✅ TOUS LES TESTS RÉUSSIS!" -ForegroundColor Green
}

Test-API
```

---

## 7. ERREURS COURANTES

### Erreur 404
- Vérifier l'URL
- Vérifier que l'application est en cours d'exécution

### Erreur 400
- Vérifier les données POST
- Vérifier les fichiers uploadés

### Erreur 500
- Consulter les logs de l'application
- Vérifier que le modèle est chargé

---

## 8. FLUX COMPLET DE TEST

1. **Enrôler un client** → POST `/clients`
2. **Ajouter signatures** → POST `/clients/{id}/signatures`
3. **Vérifier une signature** → POST `/verify`
4. **Consulter stats** → GET `/statistics`
5. **Voir détails client** → GET `/clients/{id}`
6. **Supprimer client** → DELETE `/clients/{id}`

---

**Note:** Remplacer les chemins et IDs par vos valeurs réelles!
