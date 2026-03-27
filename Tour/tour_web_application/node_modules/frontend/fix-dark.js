const fs = require('fs');
const path = require('path');

function walkDir(dir, callback) {
  fs.readdirSync(dir).forEach(f => {
    let dirPath = path.join(dir, f);
    let isDirectory = fs.statSync(dirPath).isDirectory();
    isDirectory ? walkDir(dirPath, callback) : callback(path.join(dir, f));
  });
}

walkDir(path.join(__dirname, 'src'), function(filePath) {
  if (!filePath.endsWith('.jsx')) return;
  if (filePath.includes('AdminLayout.jsx') || filePath.includes('AdminDashboard.jsx') || filePath.includes('ManageTours.jsx')) return; // ignore admin files which look fine
  
  let content = fs.readFileSync(filePath, 'utf8');
  let original = content;

  // Strip dark: classes
  content = content.replace(/dark:[A-Za-z0-9\-\/\[\]#]+/g, '');
  // Clean up double spaces caused by removal
  content = content.replace(/\s{2,}/g, ' ');
  // Clean up space before quote
  content = content.replace(/\s+\"/g, '\"');

  content = content.replace(/text-text-secondary-light/g, 'text-slate-500');
  content = content.replace(/text-text-primary-light/g, 'text-slate-900');
  content = content.replace(/border-border-light/g, 'border-[#E5E7EB]');

  if (content !== original) {
    fs.writeFileSync(filePath, content);
    console.log('Fixed:', filePath);
  }
});
