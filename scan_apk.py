import os
import re
import zipfile

project_dir = r'D:\Docs\GenericAgent\temp\atv-digital-human'
signed_apk = os.path.join(project_dir, 'app', 'build', 'outputs', 'apk', 'release', 'app-release-aligned-signed.apk')

def scan_zip_for_strings(zip_path, keywords):
    """Scan a zip file for strings containing specific keywords."""
    results = []
    try:
        with zipfile.ZipFile(zip_path, 'r') as z:
            for name in z.namelist():
                if name.endswith('.dex') or name == 'resources.arsc':
                    try:
                        data = z.read(name)
                        # Find all ASCII strings of length >= 10
                        strings = re.findall(b'[a-zA-Z0-9_\-\.]{10,}', data)
                        for s in strings:
                            try:
                                text = s.decode('ascii')
                                if any(kw in text.lower() for kw in keywords):
                                    results.append((name, text))
                            except:
                                pass
                    except Exception as e:
                        print(f"  Error scanning {name}: {e}")
    except Exception as e:
        print(f"Error opening zip: {e}")
    return results

print("=== APK Deep Scan for Sensitive Strings ===\n")

keywords = ['api_key', 'secret', 'password', 'token', 'private', 'key', 'credential']
results = scan_zip_for_strings(signed_apk, keywords)

if results:
    print(f"Found {len(results)} potential matches:")
    for file, string in results[:20]:  # Show first 20
        print(f"  - {file}: {string[:50]}")
    if len(results) > 20:
        print(f"  ... and {len(results) - 20} more")
else:
    print("No sensitive strings found.")

print("\n=== Analysis ===")
# Filter out false positives (UI labels, Android framework strings)
true_positives = []
false_positives = []
for file, string in results:
    if any(kw in string.lower() for kw in ['api_key', 'secret', 'password', 'token', 'private', 'credential']):
        if 'password' in string.lower() and 'toggle' in string.lower():  # UI label
            false_positives.append((file, string))
        elif 'key' in string.lower() and ('selector' in string.lower() or 'scheme' in string.lower()):  # UI/Theme
            false_positives.append((file, string))
        else:
            true_positives.append((file, string))
    else:
        false_positives.append((file, string))

print(f"True Positives (potential issues): {len(true_positives)}")
for file, string in true_positives[:10]:
    print(f"  - {file}: {string}")

print(f"\nFalse Positives (UI/Framework strings): {len(false_positives)}")
if false_positives:
    print("  Examples:")
    for file, string in false_positives[:5]:
        print(f"    - {file}: {string}")

print("\n=== Conclusion ===")
if true_positives:
    print("⚠️  WARNING: Potential sensitive strings found in APK!")
    print("   These need investigation to ensure they are not hardcoded secrets.")
else:
    print("✅ No hardcoded sensitive strings detected in APK.")
    print("   All matches are likely UI labels or Android framework strings.")
