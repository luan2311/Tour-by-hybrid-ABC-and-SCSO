import os
import re

directory = r'c:\Users\LUAN\Downloads\NCKH\Sourch\Tour\tour_web_application\frontend\src'

def process_file(filepath):
    if 'Admin' in filepath or 'ManageTours' in filepath:
        return
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    original = content
    # Remove dark:something
    content = re.sub(r'dark:[a-zA-Z0-9\-\/\[\]#]+', '', content)
    content = re.sub(r'\s{2,}', ' ', content)
    content = content.replace(' "', '"')
    
    # Replace custom variables
    content = content.replace('text-text-secondary-light', 'text-slate-500')
    content = content.replace('text-text-secondary-dark', '')
    content = content.replace('text-text-primary-light', 'text-slate-900')
    content = content.replace('border-border-light', 'border-[#E5E7EB]')
    content = content.replace('bg-background-light', 'bg-white')
    content = content.replace('border-border-dark', '')
    
    if content != original:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"Fixed {filepath}")

for root, _, files in os.walk(directory):
    for f in files:
        if f.endswith('.jsx'):
            process_file(os.path.join(root, f))
