/** @OnlyCurrentDoc */
const TRACKER = {
  tabs: ['START & SETUP', 'CLOSET AUDIT', '2027 CAPSULE PLANNER', 'IMPULSE SHIELD', '2027 SPEND LOG', 'PALETTE REFERENCE'],
  seasons: /* PALETTE_LOCK_START */ ["True Spring", "Warm Spring", "Light Spring", "Bright Spring", "True Summer", "Cool Summer", "Light Summer", "Soft Summer", "True Autumn", "Warm Autumn", "Soft Autumn", "Deep Autumn", "True Winter", "Cool Winter", "Bright Winter", "Deep Winter"] /* PALETTE_LOCK_END */,
  categories: ['Top', 'Bottom', 'Dress', 'Outerwear', 'Ethnic-Festive', 'Shoes', 'Bag', 'Accessory'],
  harmony: ['Yes - Core', 'Yes - Neutral', 'No - Style Around', 'No - Donate/Sell'],
  status: ['Keep', 'Alter', 'Donate/Sell'],
  decisions: ['Skipped - Saved Money!', 'Bought - Planned', 'Still Thinking'],
  quarters: ['Q1 · Jan–Mar', 'Q2 · Apr–Jun', 'Q3 · Jul–Sep', 'Q4 · Oct–Dec'],
  plannerCategories: ['Tops', 'Bottoms', 'Layers', 'Dresses/Occasion', 'Footwear', 'Bags'],
  currencies: {'₹ (INR)': '₹', '$ (USD)': '$', '£ (GBP)': '£', 'CA$ (CAD)': 'CA$'},
  lastRow: 1004,
  colors: {paper: '#FAF7F2', ink: '#1E1E1E', espresso: '#4A423B', gold: '#C8A97E', sand: '#EAE2D6',
    green: '#DFEADF', amber: '#F7E9CE', rose: '#F2DDE0'}
};

function buildWardrobeTracker() {
  const lock = LockService.getDocumentLock();
  lock.waitLock(30000);
  try {
    const book = SpreadsheetApp.getActiveSpreadsheet();
    const dashboard = book.getSheetByName(TRACKER.tabs[0]);
    const completed = dashboard && dashboard.getRange('A1').getNote() === 'Wardrobe tracker build v1';
    const existing = TRACKER.tabs.filter(name => book.getSheetByName(name));
    if (completed) {
      if (existing.length !== TRACKER.tabs.length) {
        throw new Error('A tracker tab is missing or renamed. Restore its original name before rerunning.');
      }
      refreshTrackerSettings();
      return;
    }
    if (existing.length) {
      throw new Error('Tracker tab names already exist. To preserve those tabs, build in a fresh blank spreadsheet or restore a completed copy.');
    }
    const blank = book.getSheets().find(sheet => sheet.getLastRow() === 0);
    const created = [];
    try {
      TRACKER.tabs.forEach((name, index) => {
        const sheet = book.insertSheet(name);
        created.push(sheet);
        if (index === 0) buildDashboard_(sheet);
        if (index === 1) buildCloset_(sheet);
        if (index === 2) buildPlanner_(sheet);
        if (index === 3) buildImpulse_(sheet, book.getSpreadsheetTimeZone());
        if (index === 4) buildSpend_(sheet, book.getSpreadsheetTimeZone());
        if (index === 5) buildPaletteRef_(sheet);
      });
      finishDashboard_(created[0]);
      refreshTrackerSettings();
      book.setActiveSheet(created[0]);
      SpreadsheetApp.flush();
      created[0].getRange('A1').setNote('Wardrobe tracker build v1');
    } catch (error) {
      created.reverse().forEach(sheet => book.deleteSheet(sheet));
      throw error;
    }
    if (blank && blank.getLastRow() === 0 && book.getSheets().length === 7) book.deleteSheet(blank);
  } finally {
    lock.releaseLock();
  }
}

function onOpen() {
  SpreadsheetApp.getUi().createMenu('Wardrobe tracker')
    .addItem('Refresh currency and season settings', 'refreshTrackerSettings').addToUi();
}

function onEdit(e) {
  if (!e || !e.range) return;
  const range = e.range;
  if (range.getSheet().getName() !== TRACKER.tabs[0]) return;
  if (range.getRow() <= 6 && range.getLastRow() >= 6 &&
      range.getColumn() <= 3 && range.getLastColumn() >= 3) {
    applyCurrency_(e.source);
  }
}

function refreshTrackerSettings() {
  const book = SpreadsheetApp.getActiveSpreadsheet();
  const dashboard = book.getSheetByName(TRACKER.tabs[0]);
  if (!dashboard) throw new Error('Run buildWardrobeTracker first.');
  const season = dashboard.getRange('C5');
  if (TRACKER.seasons.length === 16 && new Set(TRACKER.seasons).size === 16) {
    dropdown_(season, TRACKER.seasons);
    season.setNote('Choose your season. This setting does not change your existing closet ratings.');
  } else {
    season.clearDataValidations().setNote('The 16-season dropdown will be enabled after the palette is locked.');
  }
  applyCurrency_(book);
}

function applyCurrency_(book) {
  const dashboard = book.getSheetByName(TRACKER.tabs[0]);
  const symbol = TRACKER.currencies[dashboard.getRange('C6').getValue()];
  if (!symbol) return;
  const format = '"' + symbol + '"#,##0.00;-"'+ symbol + '"#,##0.00';
  const ranges = [
    ['C7', 'C14:C17', 'E23:F34'],
    ['E5:E1004', 'G5:G1004'],
    ['G5:G1004'],
    ['C2', 'C5:C1004', 'G5:G1004'],
    ['E5:E1004']
  ];
  TRACKER.tabs.slice(0, 5).forEach((name, index) => book.getSheetByName(name)
    .getRangeList(ranges[index]).setNumberFormat(format));
}

function base_(sheet, columns) {
  const missing = TRACKER.lastRow - sheet.getMaxRows();
  if (missing > 0) sheet.insertRowsAfter(sheet.getMaxRows(), missing);
  sheet.setHiddenGridlines(true);
  sheet.getRange(1, 1, TRACKER.lastRow, columns)
    .setFontFamily('DM Sans').setFontColor(TRACKER.colors.ink)
    .setBackground(TRACKER.colors.paper).setVerticalAlignment('middle');
}

function banner_(range) {
  range.setBackground(TRACKER.colors.ink).setFontColor('#FFFFFF').setFontWeight('bold');
}

function trackerTab_(sheet, headers, widths, note) {
  base_(sheet, headers.length);
  sheet.getRange(1, 1, 1, headers.length).merge().setValue(sheet.getName()).setFontSize(20);
  banner_(sheet.getRange(1, 1, 1, headers.length));
  sheet.setRowHeight(1, 50);
  sheet.getRange(3, 1, 1, headers.length).merge().setValue(note).setWrap(true);
  sheet.setRowHeight(3, 39);
  const table = sheet.getRange(4, 1, TRACKER.lastRow - 3, headers.length);
  table.applyRowBanding().setHeaderRowColor(TRACKER.colors.ink)
    .setFirstRowColor(TRACKER.colors.paper).setSecondRowColor('#FFFFFF');
  table.setBorder(true, true, true, true, true, true, TRACKER.colors.sand, SpreadsheetApp.BorderStyle.SOLID);
  sheet.getRange(4, 1, 1, headers.length).setValues([headers]).setWrap(true);
  banner_(sheet.getRange(4, 1, 1, headers.length));
  sheet.setRowHeight(4, 43);
  sheet.setRowHeights(5, TRACKER.lastRow - 4, 30);
  sheet.setFrozenRows(4);
  widths.forEach((width, index) => sheet.setColumnWidth(index + 1, width));
}

function dropdown_(range, values) {
  range.setDataValidation(SpreadsheetApp.newDataValidation()
    .requireValueInList(values, true).setAllowInvalid(false).build());
}

function number_(range, integer) {
  const rule = SpreadsheetApp.newDataValidation();
  if (integer) {
    const cell = range.getCell(1, 1).getA1Notation();
    rule.requireFormulaSatisfied('=OR(ISBLANK(' + cell + '),AND(ISNUMBER(' + cell +
      '),' + cell + '>=0,MOD(' + cell + ',1)=0))');
  } else {
    rule.requireNumberGreaterThanOrEqualTo(0);
  }
  range.setDataValidation(rule.setAllowInvalid(true).build());
}

function protect_(range) {
  range.protect().setDescription('Tracker formula · ' + range.getA1Notation()).setWarningOnly(true);
}

function fillFormula_(sheet, column, formula) {
  const range = sheet.getRange(5, column, TRACKER.lastRow - 4, 1);
  range.setFormulaR1C1(formula);
  protect_(range);
}

function buildCloset_(sheet) {
  trackerTab_(sheet, ['Item Name', 'Category', 'Primary Color', 'Matches My Season?', 'Purchase Price',
    'Times Worn', 'Cost-Per-Wear', 'Status'], [185, 145, 140, 185, 125, 105, 125, 135],
    'Replace the five sample rows with your own items. Leave the calculated Cost-Per-Wear column in place.');
  sheet.getRange('A5:F9').setValues([
    ['Tailored trousers', 'Bottom', 'Espresso', 'Yes - Neutral', 72, 12],
    ['Merino knit', 'Top', 'Muted teal', 'Yes - Core', 45, 9],
    ['Festive kurta', 'Ethnic-Festive', 'Deep plum', 'No - Style Around', 65, 3],
    ['Canvas tote', 'Bag', 'Sand', 'Yes - Neutral', 22, 14],
    ['Printed dress', 'Dress', 'Hot pink', 'No - Donate/Sell', 39, 0]
  ]);
  sheet.getRange('H5:H9').setValues([['Keep'], ['Keep'], ['Alter'], ['Keep'], ['Donate/Sell']]);
  dropdown_(sheet.getRange('B5:B1004'), TRACKER.categories);
  dropdown_(sheet.getRange('D5:D1004'), TRACKER.harmony);
  dropdown_(sheet.getRange('H5:H1004'), TRACKER.status);
  number_(sheet.getRange('E5:E1004'), false);
  number_(sheet.getRange('F5:F1004'), true);
  fillFormula_(sheet, 7, '=IF(OR(RC[-6]="",NOT(ISNUMBER(RC[-2]))),"",IF(RC[-1]>0,RC[-2]/RC[-1],RC[-2]))');
  const match = sheet.getRange('D5:D1004');
  const rules = TRACKER.harmony.map((label, index) => SpreadsheetApp.newConditionalFormatRule()
    .whenTextEqualTo(label).setBackground([TRACKER.colors.green, TRACKER.colors.green,
      TRACKER.colors.amber, TRACKER.colors.rose][index]).setRanges([match]).build());
  rules.push(SpreadsheetApp.newConditionalFormatRule().setGradientMinpoint(TRACKER.colors.green)
    .setGradientMaxpoint(TRACKER.colors.rose).setRanges([sheet.getRange('G5:G1004')]).build());
  sheet.setConditionalFormatRules(rules);
}

function buildPlanner_(sheet) {
  trackerTab_(sheet, ['Quarter', 'Category', 'Item or Outfit Gap', 'Already Own', 'Need to Buy',
    'Target Color from Palette', 'Target Budget'], [145, 165, 235, 105, 105, 195, 135],
    'Replace sample entries. Use the month ranges and plan for the weather and occasions where you live.');
  dropdown_(sheet.getRange('A5:A1004'), TRACKER.quarters);
  dropdown_(sheet.getRange('B5:B1004'), TRACKER.plannerCategories);
  sheet.getRange('D5:E1004').insertCheckboxes();
  number_(sheet.getRange('G5:G1004'), false);
  const sections = TRACKER.quarters.flatMap(quarter => TRACKER.plannerCategories.map(
    category => [quarter, category, '', false, false, '', '']));
  [
    [0, 'Lightweight knit', true, false, 'Use a core shade', 0],
    [3, 'Celebration outfit', false, true, 'Use a statement shade', 100],
    [7, 'Straight-leg trousers', true, false, 'Use a power neutral', 0],
    [16, 'Walkable shoes', false, true, 'Use a power neutral', 80],
    [20, 'Evening layer', false, true, 'Use a power neutral', 65]
  ].forEach(([index, ...values]) => sections[index].splice(2, 5, ...values));
  sheet.getRange(5, 1, sections.length, 7).setValues(sections);
  TRACKER.quarters.forEach((_, index) => {
    sheet.getRange(5 + index * 6, 1, 1, 7)
      .setBorder(true, null, null, null, null, null, TRACKER.colors.gold, SpreadsheetApp.BorderStyle.SOLID_MEDIUM);
  });
  sheet.setConditionalFormatRules([SpreadsheetApp.newConditionalFormatRule()
    .whenFormulaSatisfied('=AND($D5,$E5)').setBackground(TRACKER.colors.rose)
    .setRanges([sheet.getRange('D5:E1004')]).build()]);
}

function buildImpulse_(sheet, timezone) {
  trackerTab_(sheet, ['Date Spotted', 'Item & Store', 'Price', 'Matches My Palette?', 'Pairs With 3+ Items?',
    '48-Hour Verdict', 'Money Saved'], [120, 210, 110, 155, 155, 205, 125],
    'Replace sample rows. Record a verdict after 48 hours. Only logged skips count toward avoided spending.');
  sheet.getRange('A2:B2').merge().setValue('Total avoided spending');
  sheet.getRange('C2').setFormula('=SUM(G5:G1004)');
  protect_(sheet.getRange('C2'));
  sheet.getRange('A2:C2').setBackground(TRACKER.colors.sand).setFontWeight('bold');
  sheet.setRowHeight(2, 34);
  sheet.getRange('A5:A1004').setNumberFormat('dd mmm yyyy')
    .setDataValidation(SpreadsheetApp.newDataValidation().requireDate().setAllowInvalid(true).build());
  const dates = ['2027-01-07', '2027-01-16', '2027-02-02', '2027-03-06', '2027-04-02'];
  sheet.getRange('A5:A9').setValues(dates.map(date => [Utilities.parseDate(date, timezone, 'yyyy-MM-dd')]));
  sheet.getRange('B5:F9').setValues([
    ['Sequin clutch · sample', 38, 'No', 'No', TRACKER.decisions[0]],
    ['Neutral boots · sample', 78, 'Yes', 'Yes', TRACKER.decisions[1]],
    ['Bright blazer · sample', 62, 'No', 'No', TRACKER.decisions[0]],
    ['Linen scarf · sample', 25, 'Yes', 'Yes', TRACKER.decisions[2]],
    ['Beaded earrings · sample', 29, 'Yes', 'No', TRACKER.decisions[0]]
  ]);
  number_(sheet.getRange('C5:C1004'), false);
  dropdown_(sheet.getRange('D5:E1004'), ['Yes', 'No']);
  dropdown_(sheet.getRange('F5:F1004'), TRACKER.decisions);
  fillFormula_(sheet, 7, '=IF(OR(RC[-5]="",NOT(ISNUMBER(RC[-4]))),"",IF(RC[-1]="Skipped - Saved Money!",RC[-4],0))');
}

function buildSpend_(sheet, timezone) {
  trackerTab_(sheet, ['Purchase Date', 'Month', 'Category', 'Brand / Store', 'Price', 'In-Season?'],
    [140, 130, 155, 210, 115, 125],
    'Replace sample rows. Log actual purchases here (Dec 2026+ supported). The Month column is calculated; the Dashboard monthly chart summarizes Jan–Dec 2027.');
  const dates = ['2027-01-08', '2027-01-19', '2027-02-05', '2027-03-11', '2027-04-12'];
  sheet.getRange('A5:A9').setValues(dates.map(date => [Utilities.parseDate(date, timezone, 'yyyy-MM-dd')]));
  sheet.getRange('C5:F9').setValues([
    ['Bottom', 'Sample tailoring store', 72, 'Yes'],
    ['Top', 'Sample knitwear store', 45, 'Yes'],
    ['Shoes', 'Sample shoe store', 78, 'Yes'],
    ['Ethnic-Festive', 'Sample boutique', 65, 'No'],
    ['Accessory', 'Sample accessories store', 29, 'Yes']
  ]);
  sheet.getRange('A5:A1004').setNumberFormat('dd mmm yyyy')
    .setDataValidation(SpreadsheetApp.newDataValidation()
      .requireFormulaSatisfied('=OR(ISBLANK(A5),AND(ISNUMBER(A5),A5>=DATE(2026,11,1),A5<DATE(2028,1,1)))')
      .setAllowInvalid(true).build());
  fillFormula_(sheet, 2, '=IF(RC[-1]="","",DATE(YEAR(RC[-1]),MONTH(RC[-1]),1))');
  sheet.getRange('B5:B1004').setNumberFormat('mmm yyyy');
  dropdown_(sheet.getRange('C5:C1004'), TRACKER.categories);
  number_(sheet.getRange('E5:E1004'), false);
  dropdown_(sheet.getRange('F5:F1004'), ['Yes', 'No']);
}

function buildDashboard_(sheet) {
  base_(sheet, 8);
  sheet.getRange('A1:H2').merge().setValue('2027 Capsule Wardrobe & Cost-Per-Wear')
    .setFontSize(22);
  banner_(sheet.getRange('A1:H2'));
  sheet.getRange('A3:H3').merge().setValue('Start here · Enter your details and replace the sample entries in the four tracker tabs.');
  sheet.getRange('A4:A7').setValues([['Name'], ['My 16-Season Result'], ['Currency'], ['Annual Wardrobe Budget']]);
  sheet.getRange('C4:C7').setBackground(TRACKER.colors.sand);
  sheet.getRange('C6:C7').setValues([['$ (USD)'], [1200]]);
  dropdown_(sheet.getRange('C6'), Object.keys(TRACKER.currencies));
  number_(sheet.getRange('C7'), false);
  sheet.getRange('C6').setNote('Changes currency symbols only. All numeric amounts stay the same.');
  sheet.getRange('A9:H9').merge().setValue('Wardrobe at a glance');
  banner_(sheet.getRange('A9:H9'));
  sheet.getRange('A12:A17').setValues([['Total Closet Items'], ['In-Season Harmony'],
    ['Total 2027 Spent'], ['Budget Remaining'], ['Average Cost-Per-Wear'], ['Avoided Impulse Spending']]);
  sheet.getRange('C12:C17').setBackground(TRACKER.colors.sand).setFontWeight('bold');
  sheet.getRange('C13').setNumberFormat('0%');
  sheet.getRange('A18:H18').merge().setValue('Harmony uses rated items. Avoided spending comes from skipped items and stays separate from actual spending.');
  sheet.getRange('A18:H18').setWrap(true);
  sheet.setColumnWidth(1, 190);
  sheet.setColumnWidth(2, 85);
  sheet.setColumnWidth(3, 165);
  sheet.setColumnWidths(4, 5, 110);
  sheet.setRowHeights(3, 15, 30);
  sheet.setRowHeight(18, 38);
  sheet.setFrozenRows(2);
}

function finishDashboard_(sheet) {
  const closet = "'CLOSET AUDIT'!";
  const spend = "'2027 SPEND LOG'!";
  const names = closet + 'A5:A1004';
  const ratings = closet + 'D5:D1004';
  const keep = label => 'COUNTIFS(' + names + ',"<>",' + ratings + ',"' + label + '")';
  const counts = TRACKER.harmony.map(keep);
  sheet.getRange('C12:C17').setFormulas([
    ['=COUNTIF(' + names + ',"<>")'],
    ['=IFERROR((' + counts.slice(0, 2).join('+') + ')/(' + counts.join('+') + '),"")'],
    ['=SUM(E23:E34)'],
    ['=IF(C7="","",C7-C14)'],
    ['=IFERROR(AVERAGE(' + closet + 'G5:G1004),"")'],
    ["='IMPULSE SHIELD'!C2"]
  ]);
  sheet.getRange('A22:B22').setValues([['Category', 'Items']]);
  sheet.getRange('A23:A30').setValues(TRACKER.categories.map(category => [category]));
  sheet.getRange('B23:B30').setFormulas(TRACKER.categories.map((category, index) =>
    ['=COUNTIFS(' + names + ',"<>",' + closet + 'B5:B1004,A' + (index + 23) + ')']));
  sheet.getRange('D22:F22').setValues([['Month', 'Actual spend', 'Monthly budget']]);
  sheet.getRange('D23:D34').setValues(['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'].map(month => [month]));
  sheet.getRange('E23:F34').setFormulas(Array.from({length: 12}, (_, index) => {
    return ['=SUMIF(' + spend + 'B5:B1004,DATE(2027,' + (index + 1) + ',1),' + spend + 'E5:E1004)',
      '=IF($C$7="","",$C$7/12)'];
  }));
  banner_(sheet.getRange('A22:B22'));
  banner_(sheet.getRange('D22:F22'));
  ['C12:C17', 'B23:B30', 'D23:F34'].forEach(a1 => protect_(sheet.getRange(a1)));
  sheet.insertChart(sheet.newChart().asPieChart().addRange(sheet.getRange('A22:B30'))
    .setNumHeaders(1).setOption('pieHole', 0.55).setOption('title', 'Closet Breakdown by Category')
    .setOption('width', 480).setOption('height', 290).setPosition(37, 1, 0, 0).build());
  sheet.insertChart(sheet.newChart().asBarChart().addRange(sheet.getRange('D22:F34'))
    .setNumHeaders(1).setOption('title', 'Monthly 2027 Spend vs. Budget')
    .setOption('width', 480).setOption('height', 365).setPosition(53, 1, 0, 0).build());
}

/* PALETTE_REF_START */
const PALETTE_REFERENCE_ROWS = [["True Spring", "True Spring", "Core", "Fresh Coral", "#FF6F61"], ["True Spring", "True Spring", "Core", "Clear Aqua", "#2EC4B6"], ["True Spring", "True Spring", "Core", "Bright Buttercup", "#FFD13B"], ["True Spring", "True Spring", "Core", "Spring Leaf", "#6ECB63"], ["True Spring", "True Spring", "Core", "Sunlit Cobalt", "#7B8CDE"], ["True Spring", "True Spring", "Core", "Peach Blossom", "#FFAB91"], ["True Spring", "True Spring", "Core", "Lagoon Teal", "#17A2B8"], ["True Spring", "True Spring", "Core", "Crisp Watermelon", "#FF597B"], ["True Spring", "True Spring", "Core", "Daffodil Yellow", "#FFE047"], ["True Spring", "True Spring", "Core", "Mint Meadow", "#4CD99B"], ["True Spring", "True Spring", "Core", "Clear Flamingo", "#FF85A1"], ["True Spring", "True Spring", "Core", "Sky Turquoise", "#48CAE4"], ["True Spring", "True Spring", "Extended Core", "Sunlit Cherry", "#FF6E74"], ["True Spring", "True Spring", "Extended Core", "Sunlit Teal", "#00B1AE"], ["True Spring", "True Spring", "Extended Core", "Sunlit Mint", "#6DCA7E"], ["True Spring", "True Spring", "Extended Core", "Fresh Crimson", "#FF917F"], ["True Spring", "True Spring", "Extended Core", "Sunlit Pool", "#1FB3C2"], ["True Spring", "True Spring", "Extended Core", "Sunlit Ruby", "#FF7F8A"], ["True Spring", "True Spring", "Extended Core", "Sunlit Seafoam", "#00CE7A"], ["True Spring", "True Spring", "Extended Core", "Sunlit Rose", "#EF778A"], ["True Spring", "True Spring", "Accent", "Sunlit Turquoise", "#00B3CF"], ["True Spring", "True Spring", "Accent", "Sunlit Poppy", "#FF585D"], ["True Spring", "True Spring", "Accent", "Sunlit Jade", "#00C8AB"], ["True Spring", "True Spring", "Accent", "Sunlit Juniper", "#3DC75A"], ["True Spring", "True Spring", "Accent", "Fresh Poppy", "#EE806E"], ["True Spring", "True Spring", "Accent", "Sunlit Aqua", "#4DA8B4"], ["True Spring", "True Spring", "Accent", "Sunlit Garnet", "#E47277"], ["True Spring", "True Spring", "Accent", "Sunlit Basil", "#53C78B"], ["True Spring", "True Spring", "Power Neutral", "Ivory", "#FBF0D6"], ["True Spring", "True Spring", "Power Neutral", "Honey", "#E3B975"], ["True Spring", "True Spring", "Power Neutral", "Canvas", "#D7BA8D"], ["True Spring", "True Spring", "Power Neutral", "Wheat", "#EAD2A4"], ["True Spring", "True Spring", "Power Neutral", "Caramel", "#B17843"], ["True Spring", "True Spring", "Power Neutral", "Sunlit Slate", "#344E57"], ["True Spring", "True Spring", "Power Neutral", "Fresh Slate", "#251E18"], ["True Spring", "True Spring", "Power Neutral", "Sunlit Camel", "#685A46"], ["True Spring", "True Spring", "Style with Caution", "Icy Lilac", "#DDD5F8"], ["True Spring", "True Spring", "Style with Caution", "Sunlit Mulberry", "#BD237D"], ["True Spring", "True Spring", "Style with Caution", "Ash Gray", "#85868D"], ["True Spring", "True Spring", "Style with Caution", "Blue Black", "#151C31"], ["Warm Spring", "True Spring / Warm Spring", "Core", "Spiced Pumpkin", "#CF4B17"], ["Warm Spring", "True Spring / Warm Spring", "Core", "Deep Marigold", "#CC8408"], ["Warm Spring", "True Spring / Warm Spring", "Core", "Warm Olive-Lime", "#5C8F1A"], ["Warm Spring", "True Spring / Warm Spring", "Core", "Deep Warm Turquoise", "#0E7D6F"], ["Warm Spring", "True Spring / Warm Spring", "Core", "Burnt Terracotta-Coral", "#C23B1E"], ["Warm Spring", "True Spring / Warm Spring", "Core", "Golden Amber", "#CC7900"], ["Warm Spring", "True Spring / Warm Spring", "Core", "Toasted Apricot", "#C96220"], ["Warm Spring", "True Spring / Warm Spring", "Core", "Mossy Chartreuse", "#70961C"], ["Warm Spring", "True Spring / Warm Spring", "Core", "Copper Persimmon", "#B94414"], ["Warm Spring", "True Spring / Warm Spring", "Core", "Sunlit Ochre", "#BB7A02"], ["Warm Spring", "True Spring / Warm Spring", "Core", "Warm Jade-Teal", "#146F5D"], ["Warm Spring", "True Spring / Warm Spring", "Core", "Roasted Papaya", "#D75930"], ["Warm Spring", "True Spring / Warm Spring", "Extended Core", "Sunlit Vermilion", "#E15A15"], ["Warm Spring", "True Spring / Warm Spring", "Extended Core", "Sunlit Copper", "#B46E00"], ["Warm Spring", "True Spring / Warm Spring", "Extended Core", "Sunlit Matcha", "#4D9B00"], ["Warm Spring", "True Spring / Warm Spring", "Extended Core", "Sunlit Coral", "#EF5626"], ["Warm Spring", "True Spring / Warm Spring", "Extended Core", "Fresh Copper", "#CA6D00"], ["Warm Spring", "True Spring / Warm Spring", "Extended Core", "Sunlit Rust", "#DA6500"], ["Warm Spring", "True Spring / Warm Spring", "Extended Core", "Sunlit Chartreuse", "#60AB14"], ["Warm Spring", "True Spring / Warm Spring", "Extended Core", "Sunlit Cardinal", "#E4492D"], ["Warm Spring", "True Spring / Warm Spring", "Accent", "Sunlit Buttercup", "#BD8500"], ["Warm Spring", "True Spring / Warm Spring", "Accent", "Sunlit Verdigris", "#00795C"], ["Warm Spring", "True Spring / Warm Spring", "Accent", "Sunlit Salmon", "#D66936"], ["Warm Spring", "True Spring / Warm Spring", "Accent", "Fresh Vermilion", "#C95204"], ["Warm Spring", "True Spring / Warm Spring", "Accent", "Sunlit Apricot", "#E08600"], ["Warm Spring", "True Spring / Warm Spring", "Accent", "Sunlit Pine", "#5D9836"], ["Warm Spring", "True Spring / Warm Spring", "Accent", "Sunlit Tomato", "#F66725"], ["Warm Spring", "True Spring / Warm Spring", "Accent", "Clear Copper", "#AA7412"], ["Warm Spring", "True Spring / Warm Spring", "Power Neutral", "Vanilla", "#F9EBCB"], ["Warm Spring", "True Spring / Warm Spring", "Power Neutral", "Biscuit", "#E5C69A"], ["Warm Spring", "True Spring / Warm Spring", "Power Neutral", "Camel", "#C99356"], ["Warm Spring", "True Spring / Warm Spring", "Power Neutral", "Butterscotch", "#B88142"], ["Warm Spring", "True Spring / Warm Spring", "Power Neutral", "Toast", "#A36D43"], ["Warm Spring", "True Spring / Warm Spring", "Power Neutral", "Warm Ink", "#385456"], ["Warm Spring", "True Spring / Warm Spring", "Power Neutral", "Fresh Pewter", "#2F1B00"], ["Warm Spring", "True Spring / Warm Spring", "Power Neutral", "Sunlit Ash", "#625548"], ["Warm Spring", "True Spring / Warm Spring", "Style with Caution", "Powder Blue", "#C5D8ED"], ["Warm Spring", "True Spring / Warm Spring", "Style with Caution", "Plum Smoke", "#795D79"], ["Warm Spring", "True Spring / Warm Spring", "Style with Caution", "Paper White", "#FFFFFF"], ["Warm Spring", "True Spring / Warm Spring", "Style with Caution", "Blue Gray", "#6D788A"], ["Light Spring", "Light Spring", "Core", "Pastel Peach", "#FBC8B2"], ["Light Spring", "Light Spring", "Core", "Apricot Sorbet", "#F9B8A0"], ["Light Spring", "Light Spring", "Core", "Sunlit Straw", "#F9E686"], ["Light Spring", "Light Spring", "Core", "Spring Mint", "#B2E4B8"], ["Light Spring", "Light Spring", "Core", "Sunlit Terracotta", "#FBD0C4"], ["Light Spring", "Light Spring", "Core", "Pale Aqua", "#A4E4DD"], ["Light Spring", "Light Spring", "Core", "Soft Coral-Peach", "#F8A294"], ["Light Spring", "Light Spring", "Core", "Light Pistachio", "#D2E49B"], ["Light Spring", "Light Spring", "Core", "Lemon Chiffon", "#FCF0B2"], ["Light Spring", "Light Spring", "Core", "Breeze Turquoise", "#9ADAE2"], ["Light Spring", "Light Spring", "Core", "Sunlit Crimson", "#F9BCB0"], ["Light Spring", "Light Spring", "Core", "Pale Melon", "#FCE0BE"], ["Light Spring", "Light Spring", "Extended Core", "Clear Vermilion", "#FFE4D1"], ["Light Spring", "Light Spring", "Extended Core", "Pale Vermilion", "#FFD8C1"], ["Light Spring", "Light Spring", "Extended Core", "Sunlit Honey", "#E3DFA4"], ["Light Spring", "Light Spring", "Extended Core", "Fresh Mint", "#CCF2C4"], ["Light Spring", "Light Spring", "Extended Core", "Sunlit Flame", "#FFDFD3"], ["Light Spring", "Light Spring", "Extended Core", "Sunlit Lagoon", "#C2FBF1"], ["Light Spring", "Light Spring", "Extended Core", "Fresh Cardinal", "#FFCBC7"], ["Light Spring", "Light Spring", "Extended Core", "Sunlit Olive", "#E9F0C2"], ["Light Spring", "Light Spring", "Accent", "Sunlit Goldenrod", "#FDEEC9"], ["Light Spring", "Light Spring", "Accent", "Sunlit Capri", "#B2F3F5"], ["Light Spring", "Light Spring", "Accent", "Clear Crimson", "#E9C1BB"], ["Light Spring", "Light Spring", "Accent", "Sunlit Pumpkin", "#FCEAD5"], ["Light Spring", "Light Spring", "Accent", "Fresh Salmon", "#ECCDBE"], ["Light Spring", "Light Spring", "Accent", "Fresh Rust", "#FFD6B2"], ["Light Spring", "Light Spring", "Accent", "Sunlit Butterscotch", "#ECE99A"], ["Light Spring", "Light Spring", "Accent", "Fresh Pine", "#A4D59B"], ["Light Spring", "Light Spring", "Power Neutral", "Cream", "#FBF3DD"], ["Light Spring", "Light Spring", "Power Neutral", "Oat", "#EBD8B5"], ["Light Spring", "Light Spring", "Power Neutral", "Sunlit Pewter", "#D6B68D"], ["Light Spring", "Light Spring", "Power Neutral", "Sunlit Cream", "#E3CAB2"], ["Light Spring", "Light Spring", "Power Neutral", "Light Cocoa", "#B18A70"], ["Light Spring", "Light Spring", "Power Neutral", "Soft Ink", "#56727C"], ["Light Spring", "Light Spring", "Power Neutral", "Clear Pewter", "#271E19"], ["Light Spring", "Light Spring", "Power Neutral", "Fresh Ash", "#7A5248"], ["Light Spring", "Light Spring", "Style with Caution", "Aubergine", "#482C50"], ["Light Spring", "Light Spring", "Style with Caution", "Heavy Rust", "#943E27"], ["Light Spring", "Light Spring", "Style with Caution", "Pitch Black", "#000000"], ["Light Spring", "Light Spring", "Style with Caution", "Dark Olive", "#48482D"], ["Bright Spring", "Bright Spring", "Core", "Clear Coral", "#FF6458"], ["Bright Spring", "Bright Spring", "Core", "Tangerine", "#FF8C39"], ["Bright Spring", "Bright Spring", "Core", "Daffodil", "#FADD37"], ["Bright Spring", "Bright Spring", "Core", "Apple", "#87C541"], ["Bright Spring", "Bright Spring", "Core", "Lagoon", "#00B6AC"], ["Bright Spring", "Bright Spring", "Core", "Flamingo", "#FF6E83"], ["Bright Spring", "Bright Spring", "Core", "Clear Turquoise", "#0ABDD0"], ["Bright Spring", "Bright Spring", "Core", "Scarlet", "#F33E37"], ["Bright Spring", "Bright Spring", "Core", "Zest", "#ECA522"], ["Bright Spring", "Bright Spring", "Core", "Bright Kiwi", "#A9D338"], ["Bright Spring", "Bright Spring", "Core", "Watermelon", "#F95063"], ["Bright Spring", "Bright Spring", "Core", "Vivid Jade", "#12AD76"], ["Bright Spring", "Bright Spring", "Extended Core", "Clear Poppy", "#FF4B4F"], ["Bright Spring", "Bright Spring", "Extended Core", "Sunlit Persimmon", "#F05802"], ["Bright Spring", "Bright Spring", "Extended Core", "Sunlit Fern", "#5ACC31"], ["Bright Spring", "Bright Spring", "Extended Core", "Fresh Turquoise", "#00AEAE"], ["Bright Spring", "Bright Spring", "Extended Core", "Fresh Cherry", "#FF6770"], ["Bright Spring", "Bright Spring", "Extended Core", "Fresh Capri", "#00B1BC"], ["Bright Spring", "Bright Spring", "Extended Core", "Sunlit Cranberry", "#FF4D37"], ["Bright Spring", "Bright Spring", "Extended Core", "Fresh Matcha", "#ADFC51"], ["Bright Spring", "Bright Spring", "Accent", "Sunlit Peony", "#FF5676"], ["Bright Spring", "Bright Spring", "Accent", "Sunlit Leaf", "#39DE84"], ["Bright Spring", "Bright Spring", "Accent", "Fresh Garnet", "#E75B50"], ["Bright Spring", "Bright Spring", "Accent", "Vivid Coral", "#FF6A1C"], ["Bright Spring", "Bright Spring", "Accent", "Clear Mint", "#48BC1E"], ["Bright Spring", "Bright Spring", "Accent", "Clear Capri", "#00BEBE"], ["Bright Spring", "Bright Spring", "Accent", "Clear Cherry", "#E76572"], ["Bright Spring", "Bright Spring", "Accent", "Fresh Aqua", "#00B0C9"], ["Bright Spring", "Bright Spring", "Power Neutral", "Cream White", "#FFF5DF"], ["Bright Spring", "Bright Spring", "Power Neutral", "Sunlit Amber", "#DCB986"], ["Bright Spring", "Bright Spring", "Power Neutral", "Light Tan", "#C79C71"], ["Bright Spring", "Bright Spring", "Power Neutral", "Espresso", "#4A3831"], ["Bright Spring", "Bright Spring", "Power Neutral", "Clear Navy", "#233F60"], ["Bright Spring", "Bright Spring", "Power Neutral", "Warm Stone", "#A49583"], ["Bright Spring", "Bright Spring", "Power Neutral", "Sunlit Caramel", "#71573E"], ["Bright Spring", "Bright Spring", "Power Neutral", "Muted Pewter", "#7A736B"], ["Bright Spring", "Bright Spring", "Style with Caution", "Dusty Rose", "#AF7E87"], ["Bright Spring", "Bright Spring", "Style with Caution", "Muted Sage", "#899783"], ["Bright Spring", "Bright Spring", "Style with Caution", "Earth Brown", "#795742"], ["Bright Spring", "Bright Spring", "Style with Caution", "Fog Gray", "#A0A2AA"], ["True Summer", "True Summer", "Core", "Dusty Rose", "#CE94A8"], ["True Summer", "True Summer", "Core", "Misty Sky Blue", "#96BCE0"], ["True Summer", "True Summer", "Core", "Pale Lilac-Gray", "#BDB4D1"], ["True Summer", "True Summer", "Core", "Soft Seafoam", "#96CEC7"], ["True Summer", "True Summer", "Core", "Misty Navy", "#A2B0DD"], ["True Summer", "True Summer", "Core", "Watercolor Pink", "#DDACC0"], ["True Summer", "True Summer", "Core", "Misty Lagoon", "#9AC0B8"], ["True Summer", "True Summer", "Core", "Soft Heather", "#C1A4C1"], ["True Summer", "True Summer", "Core", "Cloud Blue", "#A7BDDC"], ["True Summer", "True Summer", "Core", "Blush Mauve", "#C59DAB"], ["True Summer", "True Summer", "Core", "Faded Wisteria", "#B4AAD3"], ["True Summer", "True Summer", "Core", "Misty Peacock", "#B1DBD4"], ["True Summer", "True Summer", "Extended Core", "Misty Carnation", "#BC869F"], ["True Summer", "True Summer", "Extended Core", "Misty Cornflower", "#94ABCA"], ["True Summer", "True Summer", "Extended Core", "Misty Heather", "#9788A4"], ["True Summer", "True Summer", "Extended Core", "Misty Spruce", "#8CB4B2"], ["True Summer", "True Summer", "Extended Core", "Soft Cornflower", "#90B2EB"], ["True Summer", "True Summer", "Extended Core", "Misty Rose", "#B38FA2"], ["True Summer", "True Summer", "Extended Core", "Misty Verdigris", "#A6BDB8"], ["True Summer", "True Summer", "Extended Core", "Misty Plum", "#B589AB"], ["True Summer", "True Summer", "Accent", "Misty Sky", "#9EAEC0"], ["True Summer", "True Summer", "Accent", "Misty Cerise", "#B498A3"], ["True Summer", "True Summer", "Accent", "Misty Periwinkle", "#918BB5"], ["True Summer", "True Summer", "Accent", "Misty Teal", "#84BCB5"], ["True Summer", "True Summer", "Accent", "Soft Peony", "#E3A0B7"], ["True Summer", "True Summer", "Accent", "Soft Sky", "#9BCCF9"], ["True Summer", "True Summer", "Accent", "Misty Twilight", "#8F8BA5"], ["True Summer", "True Summer", "Accent", "Misty Jade", "#A8CAC8"], ["True Summer", "True Summer", "Power Neutral", "Cool Pearl", "#EDEAF1"], ["True Summer", "True Summer", "Power Neutral", "Dove", "#BAC0CF"], ["True Summer", "True Summer", "Power Neutral", "Soft Navy", "#3C4D67"], ["True Summer", "True Summer", "Power Neutral", "Misty Dove", "#94818C"], ["True Summer", "True Summer", "Power Neutral", "Blue Charcoal", "#485364"], ["True Summer", "True Summer", "Power Neutral", "Mushroom", "#A99DA6"], ["True Summer", "True Summer", "Power Neutral", "Soft Ash", "#1E1F27"], ["True Summer", "True Summer", "Power Neutral", "Dusty Dove", "#597E9A"], ["True Summer", "True Summer", "Style with Caution", "Marigold", "#EDA816"], ["True Summer", "True Summer", "Style with Caution", "Tomato", "#E4492E"], ["True Summer", "True Summer", "Style with Caution", "Orange Copper", "#B46237"], ["True Summer", "True Summer", "Style with Caution", "Warm Khaki", "#A09665"], ["Cool Summer", "True Summer / Cool Summer", "Core", "Cool Rose-Berry", "#B8457D"], ["Cool Summer", "True Summer / Cool Summer", "Core", "Cornflower Sapphire", "#3570C2"], ["Cool Summer", "True Summer / Cool Summer", "Core", "Crisp Sea-Teal", "#1F8594"], ["Cool Summer", "True Summer / Cool Summer", "Core", "Vivid Wisteria", "#686FC7"], ["Cool Summer", "True Summer / Cool Summer", "Core", "Misty Cerulean", "#4A7CB7"], ["Cool Summer", "True Summer / Cool Summer", "Core", "Raspberry Rose", "#C24271"], ["Cool Summer", "True Summer / Cool Summer", "Core", "Atlantic Blue", "#2165A8"], ["Cool Summer", "True Summer / Cool Summer", "Core", "Cool Verdigris", "#248C8A"], ["Cool Summer", "True Summer / Cool Summer", "Core", "Orchid Mauve-Rose", "#AD5094"], ["Cool Summer", "True Summer / Cool Summer", "Core", "Cool Cerise", "#CE4D8E"], ["Cool Summer", "True Summer / Cool Summer", "Core", "Misty Sapphire", "#5866B5"], ["Cool Summer", "True Summer / Cool Summer", "Core", "Steel Azure", "#397AA6"], ["Cool Summer", "True Summer / Cool Summer", "Extended Core", "Soft Cerise", "#B05A8C"], ["Cool Summer", "True Summer / Cool Summer", "Extended Core", "Misty Denim", "#0074C3"], ["Cool Summer", "True Summer / Cool Summer", "Extended Core", "Misty Cyan", "#007F9B"], ["Cool Summer", "True Summer / Cool Summer", "Extended Core", "Dusty Sapphire", "#6775AB"], ["Cool Summer", "True Summer / Cool Summer", "Extended Core", "Soft Cerulean", "#0F7FC5"], ["Cool Summer", "True Summer / Cool Summer", "Extended Core", "Soft Carnation", "#AC5577"], ["Cool Summer", "True Summer / Cool Summer", "Extended Core", "Dusty Navy", "#5A77B8"], ["Cool Summer", "True Summer / Cool Summer", "Extended Core", "Soft Cyan", "#00858B"], ["Cool Summer", "True Summer / Cool Summer", "Accent", "Soft Rose", "#A56688"], ["Cool Summer", "True Summer / Cool Summer", "Accent", "Misty Berry", "#C34495"], ["Cool Summer", "True Summer / Cool Summer", "Accent", "Misty Ultramarine", "#496ED0"], ["Cool Summer", "True Summer / Cool Summer", "Accent", "Misty Pool", "#0D759F"], ["Cool Summer", "True Summer / Cool Summer", "Accent", "Dusty Carnation", "#BD5E85"], ["Cool Summer", "True Summer / Cool Summer", "Accent", "Dusty Cerulean", "#0080E5"], ["Cool Summer", "True Summer / Cool Summer", "Accent", "Misty Aqua", "#488190"], ["Cool Summer", "True Summer / Cool Summer", "Accent", "Soft Ultramarine", "#7678C1"], ["Cool Summer", "True Summer / Cool Summer", "Power Neutral", "Blue White", "#EFF1F7"], ["Cool Summer", "True Summer / Cool Summer", "Power Neutral", "Silver Mist", "#B4BBCB"], ["Cool Summer", "True Summer / Cool Summer", "Power Neutral", "Cool Slate", "#5F6680"], ["Cool Summer", "True Summer / Cool Summer", "Power Neutral", "Blue Navy", "#39476A"], ["Cool Summer", "True Summer / Cool Summer", "Power Neutral", "Misty Silver", "#998C9F"], ["Cool Summer", "True Summer / Cool Summer", "Power Neutral", "Soft Graphite", "#52536A"], ["Cool Summer", "True Summer / Cool Summer", "Power Neutral", "Misty Graphite", "#182027"], ["Cool Summer", "True Summer / Cool Summer", "Power Neutral", "Misty Mist-Grey", "#6D8DA7"], ["Cool Summer", "True Summer / Cool Summer", "Style with Caution", "Golden Camel", "#BF945E"], ["Cool Summer", "True Summer / Cool Summer", "Style with Caution", "Warm Coral", "#F5836A"], ["Cool Summer", "True Summer / Cool Summer", "Style with Caution", "Misty Buttercup", "#736239"], ["Cool Summer", "True Summer / Cool Summer", "Style with Caution", "Strong Apricot", "#F3A16D"], ["Light Summer", "Light Summer", "Core", "Chiffon Rose", "#FDE2F0"], ["Light Summer", "Light Summer", "Core", "Whisper Lilac", "#EEE8FD"], ["Light Summer", "Light Summer", "Core", "Baby Sky", "#DEF1FF"], ["Light Summer", "Light Summer", "Core", "Frosted Seafoam", "#DEFAF6"], ["Light Summer", "Light Summer", "Core", "Ballet Pink", "#FBE6E9"], ["Light Summer", "Light Summer", "Core", "Cool Mist Mint", "#D7F1E3"], ["Light Summer", "Light Summer", "Core", "Misty Grape", "#E2D6F0"], ["Light Summer", "Light Summer", "Core", "Soft Sapphire", "#E2EAFF"], ["Light Summer", "Light Summer", "Core", "Hydrangea Mist", "#D5D7F2"], ["Light Summer", "Light Summer", "Core", "Pastel Peony", "#F6D0E1"], ["Light Summer", "Light Summer", "Core", "Misty Fuchsia", "#ECDFEC"], ["Light Summer", "Light Summer", "Core", "Cloud Aqua", "#D9EFF3"], ["Light Summer", "Light Summer", "Extended Core", "Light Carnation", "#DFCDD3"], ["Light Summer", "Light Summer", "Extended Core", "Misty Iris", "#D7D0E1"], ["Light Summer", "Light Summer", "Extended Core", "Dusty Cornflower", "#D4E1E8"], ["Light Summer", "Light Summer", "Extended Core", "Soft Lagoon", "#D6E9E4"], ["Light Summer", "Light Summer", "Extended Core", "Misty Cardinal", "#DEC3C4"], ["Light Summer", "Light Summer", "Extended Core", "Misty Mint", "#C7D7CE"], ["Light Summer", "Light Summer", "Extended Core", "Misty Lavender", "#F7E4FF"], ["Light Summer", "Light Summer", "Extended Core", "Misty Azure", "#EBF3FF"], ["Light Summer", "Light Summer", "Accent", "Light Navy", "#CDD0E0"], ["Light Summer", "Light Summer", "Accent", "Light Rose", "#E3C2CD"], ["Light Summer", "Light Summer", "Accent", "Misty Violet", "#D0C9D1"], ["Light Summer", "Light Summer", "Accent", "Soft Aqua", "#C5E1E3"], ["Light Summer", "Light Summer", "Accent", "Soft Twilight", "#C0BCC9"], ["Light Summer", "Light Summer", "Accent", "Pale Cerulean", "#C8E3F1"], ["Light Summer", "Light Summer", "Accent", "Soft Peacock", "#C4E2DB"], ["Light Summer", "Light Summer", "Accent", "Misty Cranberry", "#CABBBB"], ["Light Summer", "Light Summer", "Power Neutral", "Porcelain", "#F4F2F8"], ["Light Summer", "Light Summer", "Power Neutral", "Pearl", "#E0DEEB"], ["Light Summer", "Light Summer", "Power Neutral", "Misty Platinum", "#C3B3BE"], ["Light Summer", "Light Summer", "Power Neutral", "Light Slate", "#9CA6BC"], ["Light Summer", "Light Summer", "Power Neutral", "Misty Ash", "#AFA0AB"], ["Light Summer", "Light Summer", "Power Neutral", "Airy Navy", "#667C9A"], ["Light Summer", "Light Summer", "Power Neutral", "Misty Charcoal", "#271D19"], ["Light Summer", "Light Summer", "Power Neutral", "Misty Taupe", "#865F51"], ["Light Summer", "Light Summer", "Style with Caution", "Dark Rust", "#913822"], ["Light Summer", "Light Summer", "Style with Caution", "Black Olive", "#464832"], ["Light Summer", "Light Summer", "Style with Caution", "Opaque Black", "#111111"], ["Light Summer", "Light Summer", "Style with Caution", "Orange Ochre", "#B97A28"], ["Soft Summer", "Soft Summer", "Core", "Smoked Mauve", "#705262"], ["Soft Summer", "Soft Summer", "Core", "Misty Peony", "#755C66"], ["Soft Summer", "Soft Summer", "Core", "Pewter Lavender", "#5C586B"], ["Soft Summer", "Soft Summer", "Core", "Stormy Slate", "#495B68"], ["Soft Summer", "Soft Summer", "Core", "Greyed Spruce", "#3E5C5F"], ["Soft Summer", "Soft Summer", "Core", "Dusty Plum-Grey", "#504056"], ["Soft Summer", "Soft Summer", "Core", "Vintage Rose-Ash", "#774B5D"], ["Soft Summer", "Soft Summer", "Core", "Lichen Sage", "#566960"], ["Soft Summer", "Soft Summer", "Core", "Flannel Lavender", "#62616C"], ["Soft Summer", "Soft Summer", "Core", "Faded Denim-Slate", "#344E65"], ["Soft Summer", "Soft Summer", "Core", "Ash Lilac", "#6C5F6E"], ["Soft Summer", "Soft Summer", "Core", "Misty Begonia", "#836471"], ["Soft Summer", "Soft Summer", "Extended Core", "Misty Mulberry", "#877280"], ["Soft Summer", "Soft Summer", "Extended Core", "Misty Flamingo", "#66585F"], ["Soft Summer", "Soft Summer", "Extended Core", "Misty Lilac", "#726D79"], ["Soft Summer", "Soft Summer", "Extended Core", "Soft Denim", "#5E6770"], ["Soft Summer", "Soft Summer", "Extended Core", "Misty Capri", "#495A5D"], ["Soft Summer", "Soft Summer", "Extended Core", "Dusty Heather", "#7F7584"], ["Soft Summer", "Soft Summer", "Extended Core", "Soft Begonia", "#8C6E76"], ["Soft Summer", "Soft Summer", "Extended Core", "Misty Seafoam", "#54605C"], ["Soft Summer", "Soft Summer", "Accent", "Misty Indigo", "#56545F"], ["Soft Summer", "Soft Summer", "Accent", "Muted Cerulean", "#677383"], ["Soft Summer", "Soft Summer", "Accent", "Soft Violet", "#7B6C80"], ["Soft Summer", "Soft Summer", "Accent", "Muted Carnation", "#927183"], ["Soft Summer", "Soft Summer", "Accent", "Misty Magenta", "#624E5A"], ["Soft Summer", "Soft Summer", "Accent", "Muted Rose", "#847479"], ["Soft Summer", "Soft Summer", "Accent", "Soft Iris", "#696579"], ["Soft Summer", "Soft Summer", "Accent", "Deep Cornflower", "#4A535B"], ["Soft Summer", "Soft Summer", "Power Neutral", "Soft White", "#EAE5EA"], ["Soft Summer", "Soft Summer", "Power Neutral", "Soft Dove", "#B8B0B6"], ["Soft Summer", "Soft Summer", "Power Neutral", "Soft Silver", "#786872"], ["Soft Summer", "Soft Summer", "Power Neutral", "Faded Navy", "#46566C"], ["Soft Summer", "Soft Summer", "Power Neutral", "Rose Mushroom", "#9C8790"], ["Soft Summer", "Soft Summer", "Power Neutral", "Slate", "#656A78"], ["Soft Summer", "Soft Summer", "Power Neutral", "Misty Black", "#271D1A"], ["Soft Summer", "Soft Summer", "Power Neutral", "Misty Sand", "#694937"], ["Soft Summer", "Soft Summer", "Style with Caution", "Orange Peel", "#EE7D29"], ["Soft Summer", "Soft Summer", "Style with Caution", "Neon Lime", "#C6FA29"], ["Soft Summer", "Soft Summer", "Style with Caution", "Bright Scarlet", "#E72534"], ["Soft Summer", "Soft Summer", "Style with Caution", "Golden Brass", "#B18C43"], ["True Autumn", "True Autumn", "Core", "Classic Rust", "#9C4A2D"], ["True Autumn", "True Autumn", "Core", "Forest Moss", "#4F6B38"], ["True Autumn", "True Autumn", "Core", "Rich Mahogany", "#873F30"], ["True Autumn", "True Autumn", "Core", "Burnished Citron", "#6E7333"], ["True Autumn", "True Autumn", "Core", "Mallard Peacock", "#276E68"], ["True Autumn", "True Autumn", "Core", "Umber Brick", "#9D4437"], ["True Autumn", "True Autumn", "Core", "Autumn Cedar", "#875333"], ["True Autumn", "True Autumn", "Core", "Woodland Fern", "#55734D"], ["True Autumn", "True Autumn", "Core", "Burnt Sienna", "#A65736"], ["True Autumn", "True Autumn", "Core", "Burnished Buttercup", "#787033"], ["True Autumn", "True Autumn", "Core", "Deep Jade-Teal", "#276464"], ["True Autumn", "True Autumn", "Core", "Chestnut Red", "#823A1D"], ["True Autumn", "True Autumn", "Extended Core", "Burnished Coral", "#6C3720"], ["True Autumn", "True Autumn", "Extended Core", "Burnished Pear", "#526136"], ["True Autumn", "True Autumn", "Extended Core", "Burnished Ruby", "#753427"], ["True Autumn", "True Autumn", "Extended Core", "Burnished Lemon", "#68632A"], ["True Autumn", "True Autumn", "Extended Core", "Burnished Jade", "#006359"], ["True Autumn", "True Autumn", "Extended Core", "Harvest Ruby", "#83302D"], ["True Autumn", "True Autumn", "Extended Core", "Burnished Tomato", "#63391B"], ["True Autumn", "True Autumn", "Extended Core", "Harvest Pear", "#415F2B"], ["True Autumn", "True Autumn", "Accent", "Harvest Tomato", "#784220"], ["True Autumn", "True Autumn", "Accent", "Burnished Daffodil", "#6D693E"], ["True Autumn", "True Autumn", "Accent", "Burnished Cyan", "#006E72"], ["True Autumn", "True Autumn", "Accent", "Burnished Flame", "#742B14"], ["True Autumn", "True Autumn", "Accent", "Harvest Coral", "#72340F"], ["True Autumn", "True Autumn", "Accent", "Smoky Citron", "#5F7045"], ["True Autumn", "True Autumn", "Accent", "Burnished Cardinal", "#792119"], ["True Autumn", "True Autumn", "Accent", "Burnished Straw", "#575414"], ["True Autumn", "True Autumn", "Power Neutral", "Cream", "#F3E4C7"], ["True Autumn", "True Autumn", "Power Neutral", "Khaki", "#A79A69"], ["True Autumn", "True Autumn", "Power Neutral", "Caramel", "#A97642"], ["True Autumn", "True Autumn", "Power Neutral", "Walnut", "#704631"], ["True Autumn", "True Autumn", "Power Neutral", "Warm Charcoal", "#514C41"], ["True Autumn", "True Autumn", "Power Neutral", "Tan", "#C3A47A"], ["True Autumn", "True Autumn", "Power Neutral", "Burnished Charcoal", "#2E1C03"], ["True Autumn", "True Autumn", "Power Neutral", "Burnished Silver", "#817870"], ["True Autumn", "True Autumn", "Style with Caution", "Icy Aqua", "#C7F1F7"], ["True Autumn", "True Autumn", "Style with Caution", "Magenta", "#C71F8A"], ["True Autumn", "True Autumn", "Style with Caution", "Blue White", "#F5FAFF"], ["True Autumn", "True Autumn", "Style with Caution", "Electric Violet", "#713EF0"], ["Warm Autumn", "True Autumn / Warm Autumn", "Core", "Golden Turmeric", "#EBB82E"], ["Warm Autumn", "True Autumn / Warm Autumn", "Core", "Toasted Apricot-Clay", "#DE944E"], ["Warm Autumn", "True Autumn / Warm Autumn", "Core", "Harvest Chartreuse", "#B5BA3E"], ["Warm Autumn", "True Autumn / Warm Autumn", "Core", "Sunlit Honey-Gold", "#FECD4F"], ["Warm Autumn", "True Autumn / Warm Autumn", "Core", "Spiced Peach-Clay", "#EC9F63"], ["Warm Autumn", "True Autumn / Warm Autumn", "Core", "Saffron Wheat", "#EFCF50"], ["Warm Autumn", "True Autumn / Warm Autumn", "Core", "Golden Ochre", "#DBA832"], ["Warm Autumn", "True Autumn / Warm Autumn", "Core", "Harvest Citron", "#A0AE3D"], ["Warm Autumn", "True Autumn / Warm Autumn", "Core", "Cinnamon Buff", "#C98945"], ["Warm Autumn", "True Autumn / Warm Autumn", "Core", "Pear Gold", "#CCC74A"], ["Warm Autumn", "True Autumn / Warm Autumn", "Core", "Burnished Spruce", "#58AD9B"], ["Warm Autumn", "True Autumn / Warm Autumn", "Core", "Warm Honey-Melon", "#E8A454"], ["Warm Autumn", "True Autumn / Warm Autumn", "Extended Core", "Burnished Apricot", "#AC7F3A"], ["Warm Autumn", "True Autumn / Warm Autumn", "Extended Core", "Burnished Cinnamon", "#C6925E"], ["Warm Autumn", "True Autumn / Warm Autumn", "Extended Core", "Harvest Straw", "#ACA939"], ["Warm Autumn", "True Autumn / Warm Autumn", "Extended Core", "Burnished Tangerine", "#BE9351"], ["Warm Autumn", "True Autumn / Warm Autumn", "Extended Core", "Harvest Apricot", "#D5892A"], ["Warm Autumn", "True Autumn / Warm Autumn", "Extended Core", "Burnished Rust", "#A38441"], ["Warm Autumn", "True Autumn / Warm Autumn", "Extended Core", "Burnished Amber", "#BD8532"], ["Warm Autumn", "True Autumn / Warm Autumn", "Extended Core", "Burnished Goldenrod", "#9B9C36"], ["Warm Autumn", "True Autumn / Warm Autumn", "Accent", "Harvest Cinnamon", "#DBA26A"], ["Warm Autumn", "True Autumn / Warm Autumn", "Accent", "Smoky Straw", "#A6A652"], ["Warm Autumn", "True Autumn / Warm Autumn", "Accent", "Harvest Rust", "#D1984C"], ["Warm Autumn", "True Autumn / Warm Autumn", "Accent", "Harvest Tangerine", "#96722A"], ["Warm Autumn", "True Autumn / Warm Autumn", "Accent", "Burnished Pumpkin", "#B98352"], ["Warm Autumn", "True Autumn / Warm Autumn", "Accent", "Harvest Buttercup", "#AAA000"], ["Warm Autumn", "True Autumn / Warm Autumn", "Accent", "Harvest Daffodil", "#E0B754"], ["Warm Autumn", "True Autumn / Warm Autumn", "Accent", "Smoky Apricot", "#B57A36"], ["Warm Autumn", "True Autumn / Warm Autumn", "Power Neutral", "Custard", "#F4E2B7"], ["Warm Autumn", "True Autumn / Warm Autumn", "Power Neutral", "Saddle", "#A76C3E"], ["Warm Autumn", "True Autumn / Warm Autumn", "Power Neutral", "Suede", "#B38A58"], ["Warm Autumn", "True Autumn / Warm Autumn", "Power Neutral", "Golden Fawn", "#C5A473"], ["Warm Autumn", "True Autumn / Warm Autumn", "Power Neutral", "Cacao", "#623C29"], ["Warm Autumn", "True Autumn / Warm Autumn", "Power Neutral", "Tobacco", "#79583A"], ["Warm Autumn", "True Autumn / Warm Autumn", "Power Neutral", "Burnished Ink", "#261E12"], ["Warm Autumn", "True Autumn / Warm Autumn", "Power Neutral", "Burnished Ash", "#827B72"], ["Warm Autumn", "True Autumn / Warm Autumn", "Style with Caution", "Icy Pink", "#F4D8EF"], ["Warm Autumn", "True Autumn / Warm Autumn", "Style with Caution", "Burnished Rose", "#AD2466"], ["Warm Autumn", "True Autumn / Warm Autumn", "Style with Caution", "Cobalt Blue", "#244BCA"], ["Warm Autumn", "True Autumn / Warm Autumn", "Style with Caution", "Harvest Spruce", "#AEE8E3"], ["Soft Autumn", "Soft Autumn", "Core", "Burnished Persimmon", "#B67E71"], ["Soft Autumn", "Soft Autumn", "Core", "Muted Apricot", "#CE997D"], ["Soft Autumn", "Soft Autumn", "Core", "Dried Thyme", "#848D6D"], ["Soft Autumn", "Soft Autumn", "Core", "Soft Olive", "#939164"], ["Soft Autumn", "Soft Autumn", "Core", "Desert Sage", "#9BA68A"], ["Soft Autumn", "Soft Autumn", "Core", "Faded Teal", "#71928B"], ["Soft Autumn", "Soft Autumn", "Core", "Toasted Peach", "#DC9E8A"], ["Soft Autumn", "Soft Autumn", "Core", "Muted Mustard", "#B39B59"], ["Soft Autumn", "Soft Autumn", "Core", "Soft Brick", "#A96D60"], ["Soft Autumn", "Soft Autumn", "Core", "Coastal Pine", "#698275"], ["Soft Autumn", "Soft Autumn", "Core", "Dusty Papaya", "#C38A71"], ["Soft Autumn", "Soft Autumn", "Core", "Pale Moss", "#A5A27C"], ["Soft Autumn", "Soft Autumn", "Extended Core", "Smoky Tomato", "#A37B70"], ["Soft Autumn", "Soft Autumn", "Extended Core", "Burnished Terracotta", "#AD8674"], ["Soft Autumn", "Soft Autumn", "Extended Core", "Burnished Chartreuse", "#979A7B"], ["Soft Autumn", "Soft Autumn", "Extended Core", "Burnished Saffron", "#9D977C"], ["Soft Autumn", "Soft Autumn", "Extended Core", "Burnished Olive", "#8A8E79"], ["Soft Autumn", "Soft Autumn", "Extended Core", "Burnished Lagoon", "#7D8F89"], ["Soft Autumn", "Soft Autumn", "Extended Core", "Harvest Persimmon", "#A57964"], ["Soft Autumn", "Soft Autumn", "Extended Core", "Harvest Goldenrod", "#AA9D6D"], ["Soft Autumn", "Soft Autumn", "Accent", "Burnished Cranberry", "#9F716C"], ["Soft Autumn", "Soft Autumn", "Accent", "Burnished Emerald", "#728076"], ["Soft Autumn", "Soft Autumn", "Accent", "Smoky Coral", "#957064"], ["Soft Autumn", "Soft Autumn", "Accent", "Burnished Honey", "#8E8B6D"], ["Soft Autumn", "Soft Autumn", "Accent", "Burnished Salmon", "#BD9081"], ["Soft Autumn", "Soft Autumn", "Accent", "Spiced Coral", "#B98D70"], ["Soft Autumn", "Soft Autumn", "Accent", "Smoky Chartreuse", "#9BA479"], ["Soft Autumn", "Soft Autumn", "Accent", "Smoky Goldenrod", "#ADA58A"], ["Soft Autumn", "Soft Autumn", "Power Neutral", "Linen", "#EFE4D2"], ["Soft Autumn", "Soft Autumn", "Power Neutral", "Driftwood", "#AA9482"], ["Soft Autumn", "Soft Autumn", "Power Neutral", "Soft Camel", "#B39672"], ["Soft Autumn", "Soft Autumn", "Power Neutral", "Putty", "#C5B59E"], ["Soft Autumn", "Soft Autumn", "Power Neutral", "Warm Cocoa", "#816858"], ["Soft Autumn", "Soft Autumn", "Power Neutral", "Deep Khaki", "#69644D"], ["Soft Autumn", "Soft Autumn", "Power Neutral", "Harvest Ash", "#2C1B17"], ["Soft Autumn", "Soft Autumn", "Power Neutral", "Burnished Platinum", "#F8C6BD"], ["Soft Autumn", "Soft Autumn", "Style with Caution", "Fuchsia", "#D8268F"], ["Soft Autumn", "Soft Autumn", "Style with Caution", "Icy Lilac", "#E7D9FA"], ["Soft Autumn", "Soft Autumn", "Style with Caution", "Blue Black", "#14172A"], ["Soft Autumn", "Soft Autumn", "Style with Caution", "Bright Orange", "#FF731D"], ["Deep Autumn", "Deep Autumn", "Core", "Espresso Oxblood", "#5E1D10"], ["Deep Autumn", "Deep Autumn", "Core", "Darkest Mustard-Bronze", "#664C0C"], ["Deep Autumn", "Deep Autumn", "Core", "Blackened Olive", "#3E4211"], ["Deep Autumn", "Deep Autumn", "Core", "Black Forest Pine", "#1F3B1E"], ["Deep Autumn", "Deep Autumn", "Core", "Abyssal Petrol", "#153D34"], ["Deep Autumn", "Deep Autumn", "Core", "Roasted Clove", "#542611"], ["Deep Autumn", "Deep Autumn", "Core", "Burnished Umber", "#693814"], ["Deep Autumn", "Deep Autumn", "Core", "Midnight Pomegranate", "#5C1717"], ["Deep Autumn", "Deep Autumn", "Core", "Dark Tamarind", "#61400E"], ["Deep Autumn", "Deep Autumn", "Core", "Deepest Bark-Moss", "#2E3C0F"], ["Deep Autumn", "Deep Autumn", "Core", "Nocturnal Lagoon", "#144A40"], ["Deep Autumn", "Deep Autumn", "Core", "Dark Paprika-Root", "#6F2D1F"], ["Deep Autumn", "Deep Autumn", "Extended Core", "Spiced Tomato", "#4C1400"], ["Deep Autumn", "Deep Autumn", "Extended Core", "Harvest Pumpkin", "#513800"], ["Deep Autumn", "Deep Autumn", "Extended Core", "Burnished Moss", "#293000"], ["Deep Autumn", "Deep Autumn", "Extended Core", "Burnished Basil", "#122F03"], ["Deep Autumn", "Deep Autumn", "Extended Core", "Smoky Spruce", "#003223"], ["Deep Autumn", "Deep Autumn", "Extended Core", "Spiced Apricot", "#562600"], ["Deep Autumn", "Deep Autumn", "Extended Core", "Dark Apricot", "#4C2900"], ["Deep Autumn", "Deep Autumn", "Extended Core", "Burnished Scarlet", "#5A0500"], ["Deep Autumn", "Deep Autumn", "Accent", "Smoky Tangerine", "#553300"], ["Deep Autumn", "Deep Autumn", "Accent", "Spiced Chartreuse", "#344302"], ["Deep Autumn", "Deep Autumn", "Accent", "Burnished Verdigris", "#00251A"], ["Deep Autumn", "Deep Autumn", "Accent", "Burnished Crimson", "#470500"], ["Deep Autumn", "Deep Autumn", "Accent", "Dark Tomato", "#3D1500"], ["Deep Autumn", "Deep Autumn", "Accent", "Harvest Honey", "#544100"], ["Deep Autumn", "Deep Autumn", "Accent", "Harvest Saffron", "#3D3A00"], ["Deep Autumn", "Deep Autumn", "Accent", "Burnished Pine", "#254218"], ["Deep Autumn", "Deep Autumn", "Power Neutral", "Parchment", "#EADBBD"], ["Deep Autumn", "Deep Autumn", "Power Neutral", "Dark Camel", "#A47C51"], ["Deep Autumn", "Deep Autumn", "Power Neutral", "Chestnut", "#754C35"], ["Deep Autumn", "Deep Autumn", "Power Neutral", "Dark Espresso", "#392922"], ["Deep Autumn", "Deep Autumn", "Power Neutral", "Deep Umber", "#52382A"], ["Deep Autumn", "Deep Autumn", "Power Neutral", "Warm Ink", "#263A3A"], ["Deep Autumn", "Deep Autumn", "Power Neutral", "Burnished Mist-Grey", "#706A61"], ["Deep Autumn", "Deep Autumn", "Power Neutral", "Burnished Graphite", "#A49D93"], ["Deep Autumn", "Deep Autumn", "Style with Caution", "Ice Lavender", "#E3D9FB"], ["Deep Autumn", "Deep Autumn", "Style with Caution", "Burnished Peacock", "#C0F1E7"], ["Deep Autumn", "Deep Autumn", "Style with Caution", "Burnished Carnation", "#EF8FBC"], ["Deep Autumn", "Deep Autumn", "Style with Caution", "Lemon Ice", "#F8F7AC"], ["True Winter", "True Winter", "Core", "Pure Blue-Red", "#D90429"], ["True Winter", "True Winter", "Core", "Primary Electric Cobalt", "#0047AB"], ["True Winter", "True Winter", "Core", "Crisp Pine-Emerald", "#00875A"], ["True Winter", "True Winter", "Core", "Pure Icy Cyan", "#9BF6FF"], ["True Winter", "True Winter", "Core", "Vivid Pure Magenta", "#E0007A"], ["True Winter", "True Winter", "Core", "Stark Icy Pink", "#FFD6EC"], ["True Winter", "True Winter", "Core", "Laser Royal Blue", "#0055D4"], ["True Winter", "True Winter", "Core", "True Jewel Emerald", "#009E6B"], ["True Winter", "True Winter", "Core", "Electric Fuchsia", "#F20089"], ["True Winter", "True Winter", "Core", "Crisp Denim", "#BDE8FF"], ["True Winter", "True Winter", "Core", "Crimson Ruby", "#C90035"], ["True Winter", "True Winter", "Core", "Pure Turquoise-Jade", "#00A88F"], ["True Winter", "True Winter", "Extended Core", "Crisp Carnation", "#DE003B"], ["True Winter", "True Winter", "Extended Core", "Crisp Peacock", "#009672"], ["True Winter", "True Winter", "Extended Core", "Crisp Aqua", "#72E8FC"], ["True Winter", "True Winter", "Extended Core", "Crisp Cerise", "#BD0042"], ["True Winter", "True Winter", "Extended Core", "Crisp Seafoam", "#369365"], ["True Winter", "True Winter", "Extended Core", "Icy Carnation", "#A5003C"], ["True Winter", "True Winter", "Extended Core", "Crisp Pink", "#D50947"], ["True Winter", "True Winter", "Extended Core", "Icy Verdigris", "#00937D"], ["True Winter", "True Winter", "Accent", "Crisp Cherry", "#C33A48"], ["True Winter", "True Winter", "Accent", "Crisp Spruce", "#009955"], ["True Winter", "True Winter", "Accent", "Glacial Blush", "#E60060"], ["True Winter", "True Winter", "Accent", "Icy Spruce", "#34A47F"], ["True Winter", "True Winter", "Accent", "Crisp Peony", "#FC0076"], ["True Winter", "True Winter", "Accent", "Icy Cerise", "#EA004D"], ["True Winter", "True Winter", "Accent", "Glacial Verdigris", "#4E9B82"], ["True Winter", "True Winter", "Accent", "Icy Peony", "#B20030"], ["True Winter", "True Winter", "Power Neutral", "Optic White", "#FFFFFF"], ["True Winter", "True Winter", "Power Neutral", "Jet Black", "#000000"], ["True Winter", "True Winter", "Power Neutral", "Blue Charcoal", "#313949"], ["True Winter", "True Winter", "Power Neutral", "Cool Navy", "#172848"], ["True Winter", "True Winter", "Power Neutral", "Pewter", "#7F899C"], ["True Winter", "True Winter", "Power Neutral", "Ice Gray", "#DDE6F0"], ["True Winter", "True Winter", "Power Neutral", "Crisp Silver", "#44647D"], ["True Winter", "True Winter", "Power Neutral", "Glacial Silver", "#B4B6DB"], ["True Winter", "True Winter", "Style with Caution", "Toasted Camel", "#BB905C"], ["True Winter", "True Winter", "Style with Caution", "Orange Clay", "#B55D37"], ["True Winter", "True Winter", "Style with Caution", "Muted Olive", "#818354"], ["True Winter", "True Winter", "Style with Caution", "Golden Cream", "#F4E1AC"], ["Cool Winter", "True Winter / Cool Winter", "Core", "Royal Amethyst", "#6624B8"], ["Cool Winter", "True Winter / Cool Winter", "Core", "Ultramarine Jewel", "#3B34AB"], ["Cool Winter", "True Winter / Cool Winter", "Core", "Cool Magenta-Plum", "#991F78"], ["Cool Winter", "True Winter / Cool Winter", "Core", "Imperial Purple", "#5228A1"], ["Cool Winter", "True Winter / Cool Winter", "Core", "Crisp Rose", "#A11C5E"], ["Cool Winter", "True Winter / Cool Winter", "Core", "Crisp Twilight", "#4D42BB"], ["Cool Winter", "True Winter / Cool Winter", "Core", "Jewel Mulberry", "#871E66"], ["Cool Winter", "True Winter / Cool Winter", "Core", "Crisp Azure", "#225882"], ["Cool Winter", "True Winter / Cool Winter", "Core", "Icy Violet", "#D8CFF7"], ["Cool Winter", "True Winter / Cool Winter", "Core", "Glacial Rose", "#ECCCE3"], ["Cool Winter", "True Winter / Cool Winter", "Core", "Polar Ice Blue", "#C8D8F5"], ["Cool Winter", "True Winter / Cool Winter", "Core", "Frost Lilac", "#DAC5EA"], ["Cool Winter", "True Winter / Cool Winter", "Extended Core", "Crisp Violet", "#6300AA"], ["Cool Winter", "True Winter / Cool Winter", "Extended Core", "Crisp Iris", "#3D12AA"], ["Cool Winter", "True Winter / Cool Winter", "Extended Core", "Crisp Raspberry", "#830071"], ["Cool Winter", "True Winter / Cool Winter", "Extended Core", "Icy Iris", "#4F33CB"], ["Cool Winter", "True Winter / Cool Winter", "Extended Core", "Crisp Orchid", "#890053"], ["Cool Winter", "True Winter / Cool Winter", "Extended Core", "Icy Twilight", "#633BB4"], ["Cool Winter", "True Winter / Cool Winter", "Extended Core", "Icy Orchid", "#7B005A"], ["Cool Winter", "True Winter / Cool Winter", "Extended Core", "Icy Denim", "#00437A"], ["Cool Winter", "True Winter / Cool Winter", "Accent", "Crisp Heather", "#E1CBFE"], ["Cool Winter", "True Winter / Cool Winter", "Accent", "Crisp Berry", "#DDBCDB"], ["Cool Winter", "True Winter / Cool Winter", "Accent", "Crisp Lilac", "#EEC9F7"], ["Cool Winter", "True Winter / Cool Winter", "Accent", "Icy Heather", "#7B01B4"], ["Cool Winter", "True Winter / Cool Winter", "Accent", "Crisp Navy", "#1328BA"], ["Cool Winter", "True Winter / Cool Winter", "Accent", "Crisp Magenta", "#930086"], ["Cool Winter", "True Winter / Cool Winter", "Accent", "Glacial Violet", "#4E0095"], ["Cool Winter", "True Winter / Cool Winter", "Accent", "Crisp Flamingo", "#8A0045"], ["Cool Winter", "True Winter / Cool Winter", "Power Neutral", "Snow White", "#F9FCFF"], ["Cool Winter", "True Winter / Cool Winter", "Power Neutral", "Ink Black", "#111521"], ["Cool Winter", "True Winter / Cool Winter", "Power Neutral", "Slate Charcoal", "#363C50"], ["Cool Winter", "True Winter / Cool Winter", "Power Neutral", "Crisp Black", "#20294E"], ["Cool Winter", "True Winter / Cool Winter", "Power Neutral", "Steel", "#8592AC"], ["Cool Winter", "True Winter / Cool Winter", "Power Neutral", "Polar Gray", "#D7E1F1"], ["Cool Winter", "True Winter / Cool Winter", "Power Neutral", "Jewel Silver", "#3D627D"], ["Cool Winter", "True Winter / Cool Winter", "Power Neutral", "Crisp Dove", "#6A6B83"], ["Cool Winter", "True Winter / Cool Winter", "Style with Caution", "Gold Ochre", "#C29935"], ["Cool Winter", "True Winter / Cool Winter", "Style with Caution", "Spiced Orange", "#C36437"], ["Cool Winter", "True Winter / Cool Winter", "Style with Caution", "Warm Taupe", "#AA8B72"], ["Cool Winter", "True Winter / Cool Winter", "Style with Caution", "Crisp Honey", "#8D7A34"], ["Bright Winter", "Bright Winter", "Core", "Neon Rose-Pink", "#FF2496"], ["Bright Winter", "Bright Winter", "Core", "Icy Azure", "#14A8FF"], ["Bright Winter", "Bright Winter", "Core", "Vivid Mint-Emerald", "#12E098"], ["Bright Winter", "Bright Winter", "Core", "Electric Violet", "#9438FF"], ["Bright Winter", "Bright Winter", "Core", "Laser Cherry", "#FF1F5A"], ["Bright Winter", "Bright Winter", "Core", "Icy Electric Aqua", "#75F8FF"], ["Bright Winter", "Bright Winter", "Core", "Neon Turquoise", "#0AD4E0"], ["Bright Winter", "Bright Winter", "Core", "Candy Flamingo-Pink", "#FF66B5"], ["Bright Winter", "Bright Winter", "Core", "Electric Azure", "#3377FF"], ["Bright Winter", "Bright Winter", "Core", "Vivid Orchid-Neon", "#D640FF"], ["Bright Winter", "Bright Winter", "Core", "Laser Lemon-Ice", "#EAFF70"], ["Bright Winter", "Bright Winter", "Core", "Glacial Mint-Ice", "#B5FFEA"], ["Bright Winter", "Bright Winter", "Extended Core", "Icy Berry", "#FF67D5"], ["Bright Winter", "Bright Winter", "Extended Core", "Crisp Capri", "#00F9FF"], ["Bright Winter", "Bright Winter", "Extended Core", "Icy Peacock", "#56FFD7"], ["Bright Winter", "Bright Winter", "Extended Core", "Crisp Grape", "#DB66FF"], ["Bright Winter", "Bright Winter", "Extended Core", "Icy Rose", "#FF4F94"], ["Bright Winter", "Bright Winter", "Extended Core", "Icy Capri", "#3FEAF7"], ["Bright Winter", "Bright Winter", "Extended Core", "Crisp Pool", "#00E2E5"], ["Bright Winter", "Bright Winter", "Extended Core", "Crisp Plum", "#FF73F2"], ["Bright Winter", "Bright Winter", "Accent", "Glacial Aqua", "#31C5FF"], ["Bright Winter", "Bright Winter", "Accent", "Crisp Fuchsia", "#EE5AE9"], ["Bright Winter", "Bright Winter", "Accent", "Glacial Peacock", "#97FFF1"], ["Bright Winter", "Bright Winter", "Accent", "Icy Magenta", "#FF4EC0"], ["Bright Winter", "Bright Winter", "Accent", "Icy Pool", "#87F0FF"], ["Bright Winter", "Bright Winter", "Accent", "Jewel Verdigris", "#91FFD5"], ["Bright Winter", "Bright Winter", "Accent", "Icy Grape", "#C063FF"], ["Bright Winter", "Bright Winter", "Accent", "Glacial Pink", "#FF317B"], ["Bright Winter", "Bright Winter", "Power Neutral", "Bright White", "#FCFEFF"], ["Bright Winter", "Bright Winter", "Power Neutral", "Black Ink", "#101521"], ["Bright Winter", "Bright Winter", "Power Neutral", "Blue Graphite", "#343D53"], ["Bright Winter", "Bright Winter", "Power Neutral", "Midnight Navy", "#1A2C55"], ["Bright Winter", "Bright Winter", "Power Neutral", "Silver Blue", "#91A4BF"], ["Bright Winter", "Bright Winter", "Power Neutral", "Icy Silver", "#E3EDF9"], ["Bright Winter", "Bright Winter", "Power Neutral", "Crisp Platinum", "#3F6580"], ["Bright Winter", "Bright Winter", "Power Neutral", "Icy Slate", "#74758D"], ["Bright Winter", "Bright Winter", "Style with Caution", "Dusty Peach", "#C89783"], ["Bright Winter", "Bright Winter", "Style with Caution", "Olive Drab", "#7A7C4E"], ["Bright Winter", "Bright Winter", "Style with Caution", "Beige Brown", "#A78F75"], ["Bright Winter", "Bright Winter", "Style with Caution", "Soft Mauve", "#A58497"], ["Deep Winter", "Deep Winter", "Core", "Crisp Blush", "#450A24"], ["Deep Winter", "Deep Winter", "Core", "Obsidian Sapphire", "#0D1740"], ["Deep Winter", "Deep Winter", "Core", "Crisp Verdigris", "#052E24"], ["Deep Winter", "Deep Winter", "Core", "Nocturnal Aubergine", "#250C33"], ["Deep Winter", "Deep Winter", "Core", "Icy Blush", "#581833"], ["Deep Winter", "Deep Winter", "Core", "Midnight Teal", "#072833"], ["Deep Winter", "Deep Winter", "Core", "Darkest Fuchsia-Plum", "#3F0C33"], ["Deep Winter", "Deep Winter", "Core", "Blackberry Ink", "#2E0F2E"], ["Deep Winter", "Deep Winter", "Core", "Crisp Jade", "#123430"], ["Deep Winter", "Deep Winter", "Core", "Deepest Damsel", "#481E36"], ["Deep Winter", "Deep Winter", "Core", "Night Indigo", "#1E143D"], ["Deep Winter", "Deep Winter", "Core", "Deep Royal Navy", "#18275A"], ["Deep Winter", "Deep Winter", "Extended Core", "Jewel Blush", "#34021D"], ["Deep Winter", "Deep Winter", "Extended Core", "Crisp Cobalt", "#0D0C41"], ["Deep Winter", "Deep Winter", "Extended Core", "Glacial Spruce", "#001F16"], ["Deep Winter", "Deep Winter", "Extended Core", "Crisp Lavender", "#300136"], ["Deep Winter", "Deep Winter", "Extended Core", "Glacial Cerise", "#380014"], ["Deep Winter", "Deep Winter", "Extended Core", "Glacial Capri", "#061C22"], ["Deep Winter", "Deep Winter", "Extended Core", "Glacial Magenta", "#290B1F"], ["Deep Winter", "Deep Winter", "Extended Core", "Glacial Grape", "#210E24"], ["Deep Winter", "Deep Winter", "Accent", "Icy Seafoam", "#002321"], ["Deep Winter", "Deep Winter", "Accent", "Icy Raspberry", "#2E0023"], ["Deep Winter", "Deep Winter", "Accent", "Glacial Heather", "#1E073D"], ["Deep Winter", "Deep Winter", "Accent", "Crisp Lapis", "#001751"], ["Deep Winter", "Deep Winter", "Accent", "Icy Flamingo", "#4F001E"], ["Deep Winter", "Deep Winter", "Accent", "Crisp Periwinkle", "#15102D"], ["Deep Winter", "Deep Winter", "Accent", "Dark Verdigris", "#162C23"], ["Deep Winter", "Deep Winter", "Accent", "Crisp Amethyst", "#301648"], ["Deep Winter", "Deep Winter", "Power Neutral", "Ice White", "#F2F6FC"], ["Deep Winter", "Deep Winter", "Power Neutral", "Black Onyx", "#10101B"], ["Deep Winter", "Deep Winter", "Power Neutral", "Storm Charcoal", "#353745"], ["Deep Winter", "Deep Winter", "Power Neutral", "Dark Navy", "#1D2843"], ["Deep Winter", "Deep Winter", "Power Neutral", "Crisp Slate", "#493644"], ["Deep Winter", "Deep Winter", "Power Neutral", "Crisp Ash", "#827986"], ["Deep Winter", "Deep Winter", "Power Neutral", "Muted Silver", "#496F8A"], ["Deep Winter", "Deep Winter", "Power Neutral", "Crisp Mist-Grey", "#83A7C5"], ["Deep Winter", "Deep Winter", "Style with Caution", "Golden Camel", "#C69C62"], ["Deep Winter", "Deep Winter", "Style with Caution", "Dusty Ochre", "#B8A052"], ["Deep Winter", "Deep Winter", "Style with Caution", "Warm Peach", "#F5B292"], ["Deep Winter", "Deep Winter", "Style with Caution", "Rust Orange", "#B86131"]];
function buildPaletteRef_(sheet) {
  const headers = ['Season', '12-Season Match', 'Group', 'Shade Name', 'Hex'];
  base_(sheet, 5);
  sheet.getRange(1, 1, 1, 5).merge().setValue('PALETTE REFERENCE (16 SEASONS x 40 SHADES)').setFontSize(18);
  banner_(sheet.getRange(1, 1, 1, 5));
  sheet.getRange(2, 1, 1, 5).setValues([headers]);
  banner_(sheet.getRange(2, 1, 1, 5));
  sheet.getRange(3, 1, PALETTE_REFERENCE_ROWS.length, 5).setValues(PALETTE_REFERENCE_ROWS);
  sheet.setFrozenRows(2);
  [150, 185, 145, 210, 100].forEach((w, i) => sheet.setColumnWidth(i + 1, w));
}
/* PALETTE_REF_END */
