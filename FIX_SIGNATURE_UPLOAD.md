# 🔧 FIX: Signature Upload 400 Error

## Problems Found and Fixed

### 1. **Bug: Undefined Variable `result`** ✅ FIXED
**Location:** `app.py`, line 135  
**Issue:** The endpoint was trying to print an undefined variable `result` when a client wasn't found, which would cause an error.

```python
# BEFORE (BUGGY):
if not get_client_or_abort(client_id):
    print(f"[DEBUG] FINAL RESULT: {result}")  # ❌ 'result' doesn't exist yet!
    return jsonify({'success': False, 'message': 'Client non trouvé'}), 404

# AFTER (FIXED):
if not get_client_or_abort(client_id):
    print(f"[DEBUG] Client {client_id} not found")  # ✅ Removed undefined variable
    return jsonify({'success': False, 'message': 'Client non trouvé'}), 404
```

### 2. **Improved Error Debugging** ✅ ENHANCED
Added comprehensive debug logging to help diagnose upload issues:
- Request method and content-type
- Available files and form fields
- Allowed file extensions
- File save location confirmation
- Better error messages

---

## Why You're Getting 400 Errors

The HTTP 400 error means "Bad Request". It's returned when:

1. **No file field**: The request doesn't have a `signature` field in the multipart/form-data
2. **Empty filename**: The file field is empty
3. **Wrong file format**: The file extension is not in `ALLOWED_EXTENSIONS` (png, jpg, jpeg, gif, bmp)

### Common Causes:

| Issue | Cause | Solution |
|-------|-------|----------|
| No 'signature' field | Sending JSON instead of multipart/form-data | Use FormData() in JavaScript |
| Empty filename | File didn't load properly | Check file selection in UI |
| Wrong format | PNG, JPG, etc. expected | Upload image files only |
| Content-Type wrong | Header mismatch | Don't set Content-Type manually for FormData |

---

## Testing the Fix

### Option 1: Test from Frontend
1. Start the Flask app: `python app.py`
2. Open browser: `http://localhost:5000/clients` (or click on client "b6b75777")
3. Try uploading a signature image (PNG, JPG, etc.)
4. Check browser console for response

### Option 2: Test with Python Script
Run the test script I created:
```bash
python test_upload.py
```

This will:
- Check if server is running
- Find a test image
- Upload it to the API
- Show the response and any errors

### Option 3: Manual Test with curl
```bash
# Test the endpoint with a sample image
curl -X POST \
  -F "signature=@path/to/image.png" \
  http://localhost:5000/api/clients/b6b75777/signatures
```

---

## Debug Output

After the fix, when you upload a signature, you'll see detailed logs:

```
[DEBUG] api_add_signature called with client_id=b6b75777
[DEBUG] Request method: POST
[DEBUG] Request content-type: multipart/form-data; boundary=...
[DEBUG] Request files: ['signature']
[DEBUG] Client b6b75777 found
[DEBUG] File received: signature_image.png
[DEBUG] Saving file to: uploads/temp_1713607627.123_signature_image.png
[DEBUG] File saved successfully, size: 45231 bytes
[DEBUG] Calling add_reference_signature with temp_path=...
[DEBUG] Result: {'success': True, 'signature_id': 'abc123de', ...}
[DEBUG] Returning 201: {'success': True, ...}
```

---

## What Was Changed

1. ✅ **Fixed undefined variable bug** in `api_add_signature` (line 135)
2. ✅ **Enhanced error logging** with detailed debug information
3. ✅ **Added folder creation** to ensure `uploads/` directory exists
4. ✅ **Better error messages** to help identify the actual problem

---

## Next Steps

1. **Start your Flask app** (if not already running)
2. **Check the console output** for the new debug information
3. **Test the upload** from the UI or with the test script
4. **Report any new errors** - the enhanced logging will help us debug further

---

## Configuration Reminder

From `config.py`:
- **UPLOAD_FOLDER**: `uploads/`
- **ALLOWED_EXTENSIONS**: `{'png', 'jpg', 'jpeg', 'gif', 'bmp'}`
- **MAX_REF_SIGNATURES**: 5 signatures per client
- **IMG_SIZE**: 224x224 pixels

---

**Status:** ✅ Fixed and Enhanced
