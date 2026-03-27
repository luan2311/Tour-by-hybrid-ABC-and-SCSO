const fs = require('fs');

const colors = {
  "surface": "#f8f9ff",
  "primary-fixed-dim": "#b2c5ff",
  "on-surface-variant": "#424654",
  "on-secondary-container": "#00714d",
  "on-tertiary-fixed-variant": "#653e00",
  "on-tertiary": "#ffffff",
  "surface-container-highest": "#d3e4fe",
  "on-primary-fixed-variant": "#0040a1",
  "secondary": "#006c49",
  "on-primary-container": "#ccd8ff",
  "secondary-container": "#6cf8bb",
  "on-error-container": "#93000a",
  "background": "#f8f9ff",
  "on-error": "#ffffff",
  "surface-dim": "#cbdbf5",
  "on-secondary": "#ffffff",
  "secondary-fixed": "#6ffbbe",
  "surface-container-low": "#eff4ff",
  "tertiary-fixed-dim": "#ffb95f",
  "on-surface": "#0b1c30",
  "surface-bright": "#f8f9ff",
  "on-primary-fixed": "#001847",
  "outline": "#737785",
  "error": "#ba1a1a",
  "error-container": "#ffdad6",
  "surface-container": "#e5eeff",
  "primary": "#0040a1",
  "on-primary": "#ffffff",
  "surface-container-lowest": "#ffffff",
  "surface-variant": "#d3e4fe",
  "surface-container-high": "#dce9ff",
  "primary-fixed": "#dae2ff",
  "outline-variant": "#c3c6d6",
  "tertiary": "#663f00",
  "inverse-on-surface": "#eaf1ff",
  "surface-tint": "#0056d2",
  "inverse-surface": "#213145",
  "on-tertiary-fixed": "#2a1700",
  "tertiary-container": "#865400",
  "inverse-primary": "#b2c5ff",
  "on-background": "#0b1c30",
  "tertiary-fixed": "#ffddb8",
  "on-tertiary-container": "#ffd29e",
  "on-secondary-fixed-variant": "#005236",
  "primary-container": "#0056d2",
  "secondary-fixed-dim": "#4edea3",
  "on-secondary-fixed": "#002113"
};

function processHtml(html) {
  let result = html;
  
  // Replace class=" with className="
  result = result.replace(/class="/g, 'className="');
  
  // Replace for=" with htmlFor="
  result = result.replace(/for="/g, 'htmlFor="');
  
  // Replace styles like style="..." with inline objects
  result = result.replace(/style="font-variation-settings:\s*'([^']+)'\s*([^,;"]+)?[;,]?"/g, "style={{fontVariationSettings: \"'$1' $2\"}}");
  result = result.replace(/style="background:\s*conic-gradient\([^"]+\);?"/g, "style={{background: 'conic-gradient(#0040a1 0% 55%, #6cf8bb 55% 85%, #ffb95f 85% 100%)'}}");
  
  // Replace color classes with explicit hex values
  for (const [key, val] of Object.entries(colors)) {
    // We need to match things like bg-primary but NOT bg-primary-fixed (which is a different key)
    // Actually going length descending is better to avoid partial matches
    const regexBg = new RegExp(`bg-${key}(?=[\\s"'/])`, 'g');
    result = result.replace(regexBg, `bg-[${val}]`);
    
    const regexText = new RegExp(`text-${key}(?=[\\s"'/])`, 'g');
    result = result.replace(regexText, `text-[${val}]`);
    
    const regexBorder = new RegExp(`border-${key}(?=[\\s"'/])`, 'g');
    result = result.replace(regexBorder, `border-[${val}]`);
    
    const regexRing = new RegExp(`ring-${key}(?=[\\s"'/])`, 'g');
    result = result.replace(regexRing, `ring-[${val}]`);
    
    const regexShadow = new RegExp(`shadow-${key}(?=[\\s"'/])`, 'g');
    result = result.replace(regexShadow, `shadow-[${val}]`);
    
    // Support opacity like bg-primary/20
    const regexBgOp = new RegExp(`bg-${key}/(\\d+)(?=[\\s"'])`, 'g');
    result = result.replace(regexBgOp, `bg-[${val}]/$1`);
    
    const regexTextOp = new RegExp(`text-${key}/(\\d+)(?=[\\s"'])`, 'g');
    result = result.replace(regexTextOp, `text-[${val}]/$1`);

    const regexBorderOp = new RegExp(`border-${key}/(\\d+)(?=[\\s"'])`, 'g');
    result = result.replace(regexBorderOp, `border-[${val}]/$1`);
    
    const regexRingOp = new RegExp(`ring-${key}/(\\d+)(?=[\\s"'])`, 'g');
    result = result.replace(regexRingOp, `ring-[${val}]/$1`);

    const regexShadowOp = new RegExp(`shadow-${key}/(\\d+)(?=[\\s"'])`, 'g');
    result = result.replace(regexShadowOp, `shadow-[${val}]/$1`);
  }
  
  // Convert standard HTML tags
  result = result.replace(/<input([^>]*?[^\/])>/g, '<input$1 />');
  result = result.replace(/<img([^>]*?[^\/])>/g, '<img$1 />');
  
  return result;
}

const dashboardHtml = fs.readFileSync('c:/Users/LUAN/Downloads/NCKH/Sourch/Tour/tour_web_application/stitch_trang_ch_tour_du_l_ch/dashboard_qu_n_tr_tour/code.html', 'utf8');
const manageToursHtml = fs.readFileSync('c:/Users/LUAN/Downloads/NCKH/Sourch/Tour/tour_web_application/stitch_trang_ch_tour_du_l_ch/qu_n_l_tour_dashboard/code.html', 'utf8');
const createModalHtml = fs.readFileSync('c:/Users/LUAN/Downloads/NCKH/Sourch/Tour/tour_web_application/stitch_trang_ch_tour_du_l_ch/create_new_tour_popup/code.html', 'utf8');

// We have to sort colors by length descending so that we match `primary-fixed` before `primary`
const sortedColorKeys = Object.keys(colors).sort((a,b) => b.length - a.length);

function processHtmlBetter(html) {
  let result = html;
  
  // Replace class=" with className="
  result = result.replace(/class="/g, 'className="');
  
  // Replace for=" with htmlFor="
  result = result.replace(/for="/g, 'htmlFor="');
  
  // Replace styles
  result = result.replace(/style="font-variation-settings:\s*'([^']+)'\s*([^,;"]+)?[;,]?"/g, "style={{fontVariationSettings: \"'$1' $2\"}}");
  result = result.replace(/style="background:\s*conic-gradient([^"]+);?"/g, "style={{background: 'conic-gradient$1'}}");

  for (const key of sortedColorKeys) {
    const val = colors[key];
    
    // Exact match keys only
    result = result.replace(new RegExp(`bg-${key}(?=[\\s"'])`, 'g'), `bg-[${val}]`);
    result = result.replace(new RegExp(`text-${key}(?=[\\s"'])`, 'g'), `text-[${val}]`);
    result = result.replace(new RegExp(`border-${key}(?=[\\s"'])`, 'g'), `border-[${val}]`);
    result = result.replace(new RegExp(`ring-${key}(?=[\\s"'])`, 'g'), `ring-[${val}]`);
    result = result.replace(new RegExp(`shadow-${key}(?=[\\s"'])`, 'g'), `shadow-[${val}]`);
    
    result = result.replace(new RegExp(`bg-${key}/(\\d+)(?=[\\s"'])`, 'g'), `bg-[${val}]/$1`);
    result = result.replace(new RegExp(`text-${key}/(\\d+)(?=[\\s"'])`, 'g'), `text-[${val}]/$1`);
    result = result.replace(new RegExp(`border-${key}/(\\d+)(?=[\\s"'])`, 'g'), `border-[${val}]/$1`);
    result = result.replace(new RegExp(`ring-${key}/(\\d+)(?=[\\s"'])`, 'g'), `ring-[${val}]/$1`);
    result = result.replace(new RegExp(`shadow-${key}/(\\d+)(?=[\\s"'])`, 'g'), `shadow-[${val}]/$1`);
  }

  // <input> self closing
  result = result.replace(/<input([^>]*?[^\/])>/g, '<input$1 />');
  result = result.replace(/<img([^>]*?[^\/])>/g, '<img$1 />');

  // <!-- ... --> to {/* ... */}
  result = result.replace(/<!--([\s\S]*?)-->/g, "{/*$1*/}");
  
  return result;
}

fs.writeFileSync('C:/Users/LUAN/Downloads/NCKH/Sourch/Tour/tour_web_application/frontend/dashboard_converted.jsx', processHtmlBetter(dashboardHtml));
fs.writeFileSync('C:/Users/LUAN/Downloads/NCKH/Sourch/Tour/tour_web_application/frontend/manage_tours_converted.jsx', processHtmlBetter(manageToursHtml));
fs.writeFileSync('C:/Users/LUAN/Downloads/NCKH/Sourch/Tour/tour_web_application/frontend/create_modal_converted.jsx', processHtmlBetter(createModalHtml));

console.log("Done converting!");
