# 2027 Capsule Wardrobe & Cost-Per-Wear Tracker

## Three setup steps

1. On a desktop browser, create a blank Google Sheet. Open **Extensions → Apps Script**, replace the default editor contents with the full contents of `build_2027_wardrobe_tracker.gs`, and save.
2. Select `buildWardrobeTracker` in the function menu and click **Run**. Review and grant the requested spreadsheet permissions. Return to Sheets and reload it. On **START & SETUP**, enter your name and annual budget, choose your season, and choose a currency in **C6**.
3. Replace the five sample entries on each tracker tab. Preserve the formula columns. Change **C6** to check the currency switch. If you change C6 programmatically or the display needs refreshing, use **Wardrobe tracker → Refresh currency and season settings**.

Enter all amounts in one currency. C6 changes symbols and formatting without conversion. The planner uses calendar quarters so you can plan for your local weather and occasions. Score wardrobe harmony against your own seasonal result and styling preferences. The 48-hour verdict is recorded manually.

Each tracker tab supports 1,000 data rows, from row 5 through 1004. Rerunning a completed build refreshes settings and preserves entries and charts. If an existing tracker tab has been renamed, restore its original name before rerunning. A fresh build refuses to overwrite existing tabs that have tracker names.

## Prepare a customer copy link

After reviewing the workbook, set the template’s sharing permissions to **Anyone with the link → Viewer** if allowed by your organization and appropriate for distribution. Start with the link that identifies the template, remove its `/edit` suffix and any trailing query string, and replace it with `/copy`.

`https://docs.google.com/spreadsheets/d/SPREADSHEET_ID/copy`

Before distributing the link, use a separate Google account with no edit access. Confirm that it can make a copy, that the five tabs and charts are present, and that C6 updates the currency throughout the copy. Keep real names, budgets, and wardrobe information out of the customer template.

## Dashboard calculations

| KPI | Calculation | Expected from the sample |
| --- | --- | --- |
| Total closet items | Count rows with an item name. | 5 |
| In-season harmony | Named items rated Core or Neutral divided by named items with any of the four ratings. Blank until an item is rated. | 60% |
| Total 2027 spent | Sum the 12 actual monthly totals from the 2027 spend log. Closet prices and planned purchases are separate. | $289.00 |
| Budget remaining | Annual budget less 2027 spent. Can go below zero. Blank when the budget is empty. | $911.00 |
| Average cost per wear | Average the numeric item-level results. Each is price divided by positive times worn, or full price when wears are blank or zero. Items without a price are excluded. | $14.65 |
| Avoided impulse spending | Sum entered prices of named items marked **Skipped - Saved Money!**. | $129.00 |

The donut groups named closet items by their recorded category. The bar chart compares monthly actual spending with one-twelfth of the annual budget. Expected actuals are January $117, February $78, March $65, April $29, and $0 from May through December. The sample monthly budget is $100.

## Verification status

- Local checks covered JavaScript syntax, the exact order of all 16 locked season names, chart builder configuration, currency edit handling across five tabs, formula protection setup, repeat-build preservation, and sample arithmetic. The Apps Script calls were exercised with mocks. Formula strings and ranges were reviewed locally.
- Live Google Sheets verification is pending. Check initial Apps Script authorization and build, formula evaluation and sample totals, chart rendering, warning prompts, buyer-copy creation and currency edits, and readability on mobile. Try an invalid spend date and a negative price to verify that Sheets rejects them, and rerun the builder after entering buyer data to confirm that entries and charts persist.
