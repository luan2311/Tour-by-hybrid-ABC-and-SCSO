const fs = require('fs');
const path = require('path');

function walkDir(dir, callback) {
  try {
    const list = fs.readdirSync(dir);
    list.forEach(f => {
      let dirPath = path.join(dir, f);
      let isDirectory = fs.statSync(dirPath).isDirectory();
      if (isDirectory) {
        walkDir(dirPath, callback);
      } else {
        callback(dirPath);
      }
    });
  } catch (err) {
    console.error(err);
  }
}

walkDir(path.join(__dirname, 'src'), function(filePath) {
  if (!filePath.endsWith('.jsx')) return;
  if (filePath.includes('Admin') || filePath.includes('ManageTours')) return;
  
  let content = fs.readFileSync(filePath, 'utf8');
  let original = content;

  // strip dark: classes
  content = content.replace(/dark:[A-Za-z0-9\-\/\[\]#]+/g, '');
  // multiple space to single
  content = content.replace(/\s{2,}/g, ' ');
  // clean up space before end quote
  content = content.replace(/\s+"/g, '"');

  content = content.replace(/text-text-secondary-light/g, 'text-slate-500');
  content = content.replace(/text-text-secondary-dark/g, '');
  content = content.replace(/text-text-primary-light/g, 'text-slate-900');
  content = content.replace(/border-border-light/g, 'border-[#E5E7EB]');
  content = content.replace(/border-border-dark/g, '');

  if (content !== original) {
    fs.writeFileSync(filePath, content);
    console.log('Fixed:', filePath);
  }
});
