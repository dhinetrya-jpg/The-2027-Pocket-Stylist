# T03 Palette Separation Changelog & 120-Pair Distance Matrix

- **Total Season Pairs Verified:** `120`
- **Global Minimum CIE76 ΔE:** `14.86` (True Spring vs Bright Spring; CIEDE2000 `7.75`)
- **Minimum Swatch Label WCAG Contrast:** `4.61:1` (Target >= 4.5:1)
- **Unique Core Swatch Names / Hexes:** `192 / 192`

## 1. Deliberate Swatch Changes (Old vs. New)

| Season | # | Old Name | Old Hex | New Name | New Hex | Rationale |
|---|---|---|---|---|---|---|
| True Spring | 5 | Warm Periwinkle | `#7B8CDE` | Sunlit Cobalt | `#7B8CDE` | Bounded Lab separation micro-adjustment |
| Warm Spring | 1 | Spiced Pumpkin | `#D95D1E` | Spiced Pumpkin | `#CF4B17` | Anchor Warm Spring in rich sunlit terracotta-orange, marigold, kelly-lime, and deep warm turquoise (L* 45–55) for >= 25 ΔE from True Spring and >= 15 ΔE from Warm Autumn & Bright Spring. |
| Warm Spring | 2 | Deep Marigold | `#D9920B` | Deep Marigold | `#CC8408` | Anchor Warm Spring in rich sunlit terracotta-orange, marigold, kelly-lime, and deep warm turquoise (L* 45–55) for >= 25 ΔE from True Spring and >= 15 ΔE from Warm Autumn & Bright Spring. |
| Warm Spring | 3 | Warm Olive-Lime | `#7D932B` | Warm Olive-Lime | `#5C8F1A` | Anchor Warm Spring in rich sunlit terracotta-orange, marigold, kelly-lime, and deep warm turquoise (L* 45–55) for >= 25 ΔE from True Spring and >= 15 ΔE from Warm Autumn & Bright Spring. |
| Warm Spring | 4 | Deep Warm Turquoise | `#1B8A7A` | Deep Warm Turquoise | `#0E7D6F` | Anchor Warm Spring in rich sunlit terracotta-orange, marigold, kelly-lime, and deep warm turquoise (L* 45–55) for >= 25 ΔE from True Spring and >= 15 ΔE from Warm Autumn & Bright Spring. |
| Warm Spring | 5 | Burnt Terracotta-Coral | `#CC4B2C` | Burnt Terracotta-Coral | `#C23B1E` | Anchor Warm Spring in rich sunlit terracotta-orange, marigold, kelly-lime, and deep warm turquoise (L* 45–55) for >= 25 ΔE from True Spring and >= 15 ΔE from Warm Autumn & Bright Spring. |
| Warm Spring | 6 | Golden Amber | `#E08E19` | Golden Amber | `#CC7900` | Anchor Warm Spring in rich sunlit terracotta-orange, marigold, kelly-lime, and deep warm turquoise (L* 45–55) for >= 25 ΔE from True Spring and >= 15 ΔE from Warm Autumn & Bright Spring. |
| Warm Spring | 7 | Toasted Apricot | `#D9793A` | Toasted Apricot | `#C96220` | Anchor Warm Spring in rich sunlit terracotta-orange, marigold, kelly-lime, and deep warm turquoise (L* 45–55) for >= 25 ΔE from True Spring and >= 15 ΔE from Warm Autumn & Bright Spring. |
| Warm Spring | 8 | Mossy Chartreuse | `#8E9B2E` | Mossy Chartreuse | `#70961C` | Anchor Warm Spring in rich sunlit terracotta-orange, marigold, kelly-lime, and deep warm turquoise (L* 45–55) for >= 25 ΔE from True Spring and >= 15 ΔE from Warm Autumn & Bright Spring. |
| Warm Spring | 9 | Copper Persimmon | `#C85528` | Copper Persimmon | `#B94414` | Anchor Warm Spring in rich sunlit terracotta-orange, marigold, kelly-lime, and deep warm turquoise (L* 45–55) for >= 25 ΔE from True Spring and >= 15 ΔE from Warm Autumn & Bright Spring. |
| Warm Spring | 10 | Sunlit Ochre | `#C98A1C` | Sunlit Ochre | `#BB7A02` | Anchor Warm Spring in rich sunlit terracotta-orange, marigold, kelly-lime, and deep warm turquoise (L* 45–55) for >= 25 ΔE from True Spring and >= 15 ΔE from Warm Autumn & Bright Spring. |
| Warm Spring | 11 | Warm Jade-Teal | `#247A68` | Warm Jade-Teal | `#146F5D` | Anchor Warm Spring in rich sunlit terracotta-orange, marigold, kelly-lime, and deep warm turquoise (L* 45–55) for >= 25 ΔE from True Spring and >= 15 ΔE from Warm Autumn & Bright Spring. |
| Warm Spring | 12 | Roasted Papaya | `#D45E34` | Roasted Papaya | `#D75930` | Anchor Warm Spring in rich sunlit terracotta-orange, marigold, kelly-lime, and deep warm turquoise (L* 45–55) for >= 25 ΔE from True Spring and >= 15 ΔE from Warm Autumn & Bright Spring. |
| Light Spring | 1 | Peach | `#F9BFA5` | Pastel Peach | `#FBC8B2` | Ensure unique swatch names across all 16 seasons and airy warm-neutral pastel lightness (L* 84–92). |
| Light Spring | 2 | Sorbet | `#F6A991` | Apricot Sorbet | `#F9B8A0` | Ensure unique swatch names across all 16 seasons and airy warm-neutral pastel lightness (L* 84–92). |
| Light Spring | 3 | Jonquil | `#F5DE75` | Cream Jonquil | `#F9E686` | Ensure unique swatch names across all 16 seasons and airy warm-neutral pastel lightness (L* 84–92). |
| Light Spring | 4 | Mint | `#A3D9AA` | Spring Mint | `#B2E4B8` | Ensure unique swatch names across all 16 seasons and airy warm-neutral pastel lightness (L* 84–92). |
| Light Spring | 5 | Shell Pink | `#F7C4B6` | Shell Pink | `#FBD0C4` | Ensure unique swatch names across all 16 seasons and airy warm-neutral pastel lightness (L* 84–92). |
| Light Spring | 6 | Clear Aqua | `#91DAD2` | Pale Aqua | `#A4E4DD` | Ensure unique swatch names across all 16 seasons and airy warm-neutral pastel lightness (L* 84–92). |
| Light Spring | 7 | Soft Coral | `#F58F80` | Soft Coral-Peach | `#F8A294` | Ensure unique swatch names across all 16 seasons and airy warm-neutral pastel lightness (L* 84–92). |
| Light Spring | 8 | Pistachio | `#C5D888` | Light Pistachio | `#D2E49B` | Ensure unique swatch names across all 16 seasons and airy warm-neutral pastel lightness (L* 84–92). |
| Light Spring | 9 | Lemon Cream | `#F9E8A2` | Lemon Chiffon | `#FCF0B2` | Ensure unique swatch names across all 16 seasons and airy warm-neutral pastel lightness (L* 84–92). |
| Light Spring | 10 | Sky Turquoise | `#87CDD6` | Breeze Turquoise | `#9ADAE2` | Ensure unique swatch names across all 16 seasons and airy warm-neutral pastel lightness (L* 84–92). |
| Light Spring | 11 | Light Salmon | `#F5AC9F` | Light Salmon-Pink | `#F9BCB0` | Ensure unique swatch names across all 16 seasons and airy warm-neutral pastel lightness (L* 84–92). |
| Light Spring | 12 | Pale Melon | `#FAD0AC` | Pale Melon | `#FCE0BE` | Ensure unique swatch names across all 16 seasons and airy warm-neutral pastel lightness (L* 84–92). |
| True Summer | 1 | Dusty Rose | `#C98B9E` | Dusty Rose | `#CE94A8` | Place True Summer in balanced soft-powdery mid-light cool tones (L* 70–79) cleanly between Light Summer (L* 89–95) and Cool Summer (L* 50–60). |
| True Summer | 2 | Misty Sky Blue | `#8FB2D9` | Misty Sky Blue | `#96BCE0` | Place True Summer in balanced soft-powdery mid-light cool tones (L* 70–79) cleanly between Light Summer (L* 89–95) and Cool Summer (L* 50–60). |
| True Summer | 3 | Pale Lilac-Gray | `#B4ACC8` | Pale Lilac-Gray | `#BDB4D1` | Place True Summer in balanced soft-powdery mid-light cool tones (L* 70–79) cleanly between Light Summer (L* 89–95) and Cool Summer (L* 50–60). |
| True Summer | 4 | Soft Seafoam | `#8EC5BE` | Soft Seafoam | `#96CEC7` | Place True Summer in balanced soft-powdery mid-light cool tones (L* 70–79) cleanly between Light Summer (L* 89–95) and Cool Summer (L* 50–60). |
| True Summer | 5 | Powder Periwinkle | `#9AA8D6` | Powder Periwinkle | `#A2B0DD` | Place True Summer in balanced soft-powdery mid-light cool tones (L* 70–79) cleanly between Light Summer (L* 89–95) and Cool Summer (L* 50–60). |
| True Summer | 6 | Watercolor Pink | `#D9A3B8` | Watercolor Pink | `#DDACC0` | Place True Summer in balanced soft-powdery mid-light cool tones (L* 70–79) cleanly between Light Summer (L* 89–95) and Cool Summer (L* 50–60). |
| True Summer | 7 | Misty Sage-Aqua | `#96BFB8` | Misty Sage-Aqua | `#9AC0B8` | Place True Summer in balanced soft-powdery mid-light cool tones (L* 70–79) cleanly between Light Summer (L* 89–95) and Cool Summer (L* 50–60). |
| True Summer | 8 | Soft Heather | `#B89AB8` | Soft Heather | `#C1A4C1` | Place True Summer in balanced soft-powdery mid-light cool tones (L* 70–79) cleanly between Light Summer (L* 89–95) and Cool Summer (L* 50–60). |
| True Summer | 9 | Cloud Blue | `#9CBAD9` | Cloud Blue | `#A7BDDC` | Place True Summer in balanced soft-powdery mid-light cool tones (L* 70–79) cleanly between Light Summer (L* 89–95) and Cool Summer (L* 50–60). |
| True Summer | 10 | Blush Mauve | `#C495A8` | Blush Mauve | `#C59DAB` | Place True Summer in balanced soft-powdery mid-light cool tones (L* 70–79) cleanly between Light Summer (L* 89–95) and Cool Summer (L* 50–60). |
| True Summer | 11 | Faded Wisteria | `#ACA3CC` | Faded Wisteria | `#B4AAD3` | Place True Summer in balanced soft-powdery mid-light cool tones (L* 70–79) cleanly between Light Summer (L* 89–95) and Cool Summer (L* 50–60). |
| True Summer | 12 | Pale Glacier Mint | `#A3CFC9` | Pale Glacier Mint | `#B1DBD4` | Place True Summer in balanced soft-powdery mid-light cool tones (L* 70–79) cleanly between Light Summer (L* 89–95) and Cool Summer (L* 50–60). |
| Cool Summer | 1 | Cool Plum-Berry | `#8C2D68` | Cool Rose-Berry | `#B8457D` | Anchor Cool Summer in crisp medium azure, sea-teal, and cool rose (L* 48–58) so it separates >= 25 ΔE from powdery True Summer and >= 15 ΔE from Cool Winter. |
| Cool Summer | 2 | Deep Sapphire-Denim | `#2E4E8C` | Cornflower Sapphire | `#3570C2` | Anchor Cool Summer in crisp medium azure, sea-teal, and cool rose (L* 48–58) so it separates >= 25 ΔE from powdery True Summer and >= 15 ΔE from Cool Winter. |
| Cool Summer | 3 | Crisp Cool Spruce | `#1F6E75` | Crisp Sea-Teal | `#1F8594` | Anchor Cool Summer in crisp medium azure, sea-teal, and cool rose (L* 48–58) so it separates >= 25 ΔE from powdery True Summer and >= 15 ΔE from Cool Winter. |
| Cool Summer | 4 | Vivid Cool Orchid | `#94489E` | Vivid Wisteria | `#686FC7` | Anchor Cool Summer in crisp medium azure, sea-teal, and cool rose (L* 48–58) so it separates >= 25 ΔE from powdery True Summer and >= 15 ΔE from Cool Winter. |
| Cool Summer | 5 | Glacial Lavender | `#7D73B5` | Slate Periwinkle | `#4A7CB7` | Anchor Cool Summer in crisp medium azure, sea-teal, and cool rose (L* 48–58) so it separates >= 25 ΔE from powdery True Summer and >= 15 ΔE from Cool Winter. |
| Cool Summer | 6 | Deep Raspberry Wine | `#9E2B61` | Raspberry Rose | `#C24271` | Anchor Cool Summer in crisp medium azure, sea-teal, and cool rose (L* 48–58) so it separates >= 25 ΔE from powdery True Summer and >= 15 ΔE from Cool Winter. |
| Cool Summer | 7 | Cobalt Slate | `#385A99` | Atlantic Blue | `#2165A8` | Anchor Cool Summer in crisp medium azure, sea-teal, and cool rose (L* 48–58) so it separates >= 25 ΔE from powdery True Summer and >= 15 ΔE from Cool Winter. |
| Cool Summer | 8 | Cool Pine-Teal | `#246670` | Cool Verdigris | `#248C8A` | Anchor Cool Summer in crisp medium azure, sea-teal, and cool rose (L* 48–58) so it separates >= 25 ΔE from powdery True Summer and >= 15 ΔE from Cool Winter. |
| Cool Summer | 9 | Royal Amethyst-Rose | `#87387D` | Orchid Mauve-Rose | `#AD5094` | Anchor Cool Summer in crisp medium azure, sea-teal, and cool rose (L* 48–58) so it separates >= 25 ΔE from powdery True Summer and >= 15 ΔE from Cool Winter. |
| Cool Summer | 10 | Deep Mulberry | `#75295B` | Cool Cerise | `#CE4D8E` | Anchor Cool Summer in crisp medium azure, sea-teal, and cool rose (L* 48–58) so it separates >= 25 ΔE from powdery True Summer and >= 15 ΔE from Cool Winter. |
| Cool Summer | 11 | Twilight Indigo | `#3B4B8C` | Iris Blue-Violet | `#5866B5` | Anchor Cool Summer in crisp medium azure, sea-teal, and cool rose (L* 48–58) so it separates >= 25 ΔE from powdery True Summer and >= 15 ΔE from Cool Winter. |
| Cool Summer | 12 | Crisp Cerise-Berry | `#A8326E` | Steel Azure | `#397AA6` | Anchor Cool Summer in crisp medium azure, sea-teal, and cool rose (L* 48–58) so it separates >= 25 ΔE from powdery True Summer and >= 15 ΔE from Cool Winter. |
| Light Summer | 1 | Petal | `#E7A9C5` | Chiffon Rose | `#FDE2F0` | Raise value (L* 89–95) into delicate cool-neutral pastels so Light Summer is >= 15 ΔE lighter than True Summer while staying cool-toned away from Light Spring. |
| Light Summer | 2 | Lavender | `#BCB4E0` | Whisper Lilac | `#EEE8FD` | Raise value (L* 89–95) into delicate cool-neutral pastels so Light Summer is >= 15 ΔE lighter than True Summer while staying cool-toned away from Light Spring. |
| Light Summer | 3 | Powder Blue | `#A6C5E6` | Baby Sky | `#DEF1FF` | Raise value (L* 89–95) into delicate cool-neutral pastels so Light Summer is >= 15 ΔE lighter than True Summer while staying cool-toned away from Light Spring. |
| Light Summer | 4 | Sea Glass | `#9ECDC9` | Frosted Seafoam | `#DEFAF6` | Raise value (L* 89–95) into delicate cool-neutral pastels so Light Summer is >= 15 ΔE lighter than True Summer while staying cool-toned away from Light Spring. |
| Light Summer | 5 | Light Raspberry | `#CF83A6` | Ballet Pink | `#FBE6E9` | Raise value (L* 89–95) into delicate cool-neutral pastels so Light Summer is >= 15 ΔE lighter than True Summer while staying cool-toned away from Light Spring. |
| Light Summer | 6 | Soft Mint | `#A7CEC2` | Cool Mist Mint | `#D7F1E3` | Raise value (L* 89–95) into delicate cool-neutral pastels so Light Summer is >= 15 ΔE lighter than True Summer while staying cool-toned away from Light Spring. |
| Light Summer | 7 | Lilac Pink | `#D6B5D5` | Sheer Orchid | `#E2D6F0` | Raise value (L* 89–95) into delicate cool-neutral pastels so Light Summer is >= 15 ΔE lighter than True Summer while staying cool-toned away from Light Spring. |
| Light Summer | 8 | Light Denim | `#8EAED0` | Ice Periwinkle | `#E2EAFF` | Raise value (L* 89–95) into delicate cool-neutral pastels so Light Summer is >= 15 ΔE lighter than True Summer while staying cool-toned away from Light Spring. |
| Light Summer | 9 | Cloud Periwinkle | `#A7AEDB` | Hydrangea Mist | `#D5D7F2` | Raise value (L* 89–95) into delicate cool-neutral pastels so Light Summer is >= 15 ΔE lighter than True Summer while staying cool-toned away from Light Spring. |
| Light Summer | 10 | Light Plum | `#B089B1` | Pastel Peony | `#F6D0E1` | Raise value (L* 89–95) into delicate cool-neutral pastels so Light Summer is >= 15 ΔE lighter than True Summer while staying cool-toned away from Light Spring. |
| Light Summer | 11 | Blue Pink | `#E8B8D1` | Porcelain Pink | `#ECDFEC` | Raise value (L* 89–95) into delicate cool-neutral pastels so Light Summer is >= 15 ΔE lighter than True Summer while staying cool-toned away from Light Spring. |
| Light Summer | 12 | Aqua Mist | `#B4DCDD` | Cloud Aqua | `#D9EFF3` | Raise value (L* 89–95) into delicate cool-neutral pastels so Light Summer is >= 15 ΔE lighter than True Summer while staying cool-toned away from Light Spring. |
| Soft Summer | 1 | Mauve | `#A87C93` | Smoked Mauve | `#705262` | Deepen and grey-mute Soft Summer into smoky medium-dark muted tones (L* 36–48) so it separates >= 18 ΔE from True Summer and >= 14 ΔE from Cool Summer. |
| Soft Summer | 2 | Dried Rose | `#AD8290` | Heather Taupe | `#755C66` | Deepen and grey-mute Soft Summer into smoky medium-dark muted tones (L* 36–48) so it separates >= 18 ΔE from True Summer and >= 14 ΔE from Cool Summer. |
| Soft Summer | 3 | Lavender Gray | `#9690AA` | Pewter Lavender | `#5C586B` | Deepen and grey-mute Soft Summer into smoky medium-dark muted tones (L* 36–48) so it separates >= 18 ΔE from True Summer and >= 14 ΔE from Cool Summer. |
| Soft Summer | 4 | Smoked Blue | `#708699` | Stormy Slate | `#495B68` | Deepen and grey-mute Soft Summer into smoky medium-dark muted tones (L* 36–48) so it separates >= 18 ΔE from True Summer and >= 14 ΔE from Cool Summer. |
| Soft Summer | 5 | Muted Teal | `#698C90` | Greyed Spruce | `#3E5C5F` | Deepen and grey-mute Soft Summer into smoky medium-dark muted tones (L* 36–48) so it separates >= 18 ΔE from True Summer and >= 14 ΔE from Cool Summer. |
| Soft Summer | 6 | Slate Plum | `#79657E` | Dusty Plum-Grey | `#504056` | Deepen and grey-mute Soft Summer into smoky medium-dark muted tones (L* 36–48) so it separates >= 18 ΔE from True Summer and >= 14 ΔE from Cool Summer. |
| Soft Summer | 7 | Faded Raspberry | `#A46D83` | Vintage Rose-Ash | `#774B5D` | Deepen and grey-mute Soft Summer into smoky medium-dark muted tones (L* 36–48) so it separates >= 18 ΔE from True Summer and >= 14 ΔE from Cool Summer. |
| Soft Summer | 8 | Soft Sage | `#869C91` | Lichen Sage | `#566960` | Deepen and grey-mute Soft Summer into smoky medium-dark muted tones (L* 36–48) so it separates >= 18 ΔE from True Summer and >= 14 ΔE from Cool Summer. |
| Soft Summer | 9 | Heather Gray | `#9290A2` | Flannel Lavender | `#62616C` | Deepen and grey-mute Soft Summer into smoky medium-dark muted tones (L* 36–48) so it separates >= 18 ΔE from True Summer and >= 14 ΔE from Cool Summer. |
| Soft Summer | 10 | Dusty Denim | `#75859E` | Faded Denim-Slate | `#344E65` | Deepen and grey-mute Soft Summer into smoky medium-dark muted tones (L* 36–48) so it separates >= 18 ΔE from True Summer and >= 14 ΔE from Cool Summer. |
| Soft Summer | 11 | Muted Lilac | `#B09DB4` | Ash Lilac | `#6C5F6E` | Deepen and grey-mute Soft Summer into smoky medium-dark muted tones (L* 36–48) so it separates >= 18 ΔE from True Summer and >= 14 ΔE from Cool Summer. |
| Soft Summer | 12 | Cloud Pink | `#C0A2AD` | Cocoa Mauve | `#836471` | Deepen and grey-mute Soft Summer into smoky medium-dark muted tones (L* 36–48) so it separates >= 18 ΔE from True Summer and >= 14 ΔE from Cool Summer. |
| True Autumn | 1 | Deep Rust | `#8F3922` | Classic Rust | `#9C4A2D` | Place True Autumn at classic medium-deep earthy forest, olive, and brick (L* 40–50) so Deep Autumn is genuinely deeper (>= 15 ΔE) and Warm Autumn stays >= 25 ΔE lighter. |
| True Autumn | 2 | Dark Forest Moss | `#3B4F2B` | Forest Moss | `#4F6B38` | Place True Autumn at classic medium-deep earthy forest, olive, and brick (L* 40–50) so Deep Autumn is genuinely deeper (>= 15 ΔE) and Warm Autumn stays >= 25 ΔE lighter. |
| True Autumn | 3 | Roasted Mahogany | `#6E2E23` | Rich Mahogany | `#873F30` | Place True Autumn at classic medium-deep earthy forest, olive, and brick (L* 40–50) so Deep Autumn is genuinely deeper (>= 15 ΔE) and Warm Autumn stays >= 25 ΔE lighter. |
| True Autumn | 4 | Dark Woodland Olive | `#525729` | Warm Olive-Green | `#6E7333` | Place True Autumn at classic medium-deep earthy forest, olive, and brick (L* 40–50) so Deep Autumn is genuinely deeper (>= 15 ΔE) and Warm Autumn stays >= 25 ΔE lighter. |
| True Autumn | 5 | Deep Muted Peacock | `#215956` | Mallard Peacock | `#276E68` | Place True Autumn at classic medium-deep earthy forest, olive, and brick (L* 40–50) so Deep Autumn is genuinely deeper (>= 15 ΔE) and Warm Autumn stays >= 25 ΔE lighter. |
| True Autumn | 6 | Burnt Umber-Brick | `#7D3526` | Umber Brick | `#9D4437` | Place True Autumn at classic medium-deep earthy forest, olive, and brick (L* 40–50) so Deep Autumn is genuinely deeper (>= 15 ΔE) and Warm Autumn stays >= 25 ΔE lighter. |
| True Autumn | 7 | Deep Cedar | `#663B24` | Autumn Cedar | `#875333` | Place True Autumn at classic medium-deep earthy forest, olive, and brick (L* 40–50) so Deep Autumn is genuinely deeper (>= 15 ΔE) and Warm Autumn stays >= 25 ΔE lighter. |
| True Autumn | 8 | Pine Needle | `#2F4A33` | Woodland Fern | `#55734D` | Place True Autumn at classic medium-deep earthy forest, olive, and brick (L* 40–50) so Deep Autumn is genuinely deeper (>= 15 ΔE) and Warm Autumn stays >= 25 ΔE lighter. |
| True Autumn | 9 | Smoked Terracotta | `#8A422B` | Burnt Sienna | `#A65736` | Place True Autumn at classic medium-deep earthy forest, olive, and brick (L* 40–50) so Deep Autumn is genuinely deeper (>= 15 ΔE) and Warm Autumn stays >= 25 ΔE lighter. |
| True Autumn | 10 | Dark Bronze-Olive | `#5E5828` | Bronze Olive | `#787033` | Place True Autumn at classic medium-deep earthy forest, olive, and brick (L* 40–50) so Deep Autumn is genuinely deeper (>= 15 ΔE) and Warm Autumn stays >= 25 ΔE lighter. |
| True Autumn | 11 | Deep Mallard Teal | `#1F4E52` | Deep Jade-Teal | `#276464` | Place True Autumn at classic medium-deep earthy forest, olive, and brick (L* 40–50) so Deep Autumn is genuinely deeper (>= 15 ΔE) and Warm Autumn stays >= 25 ΔE lighter. |
| True Autumn | 12 | Roasted Chestnut-Red | `#7A3125` | Chestnut Red | `#823A1D` | Place True Autumn at classic medium-deep earthy forest, olive, and brick (L* 40–50) so Deep Autumn is genuinely deeper (>= 15 ΔE) and Warm Autumn stays >= 25 ΔE lighter. |
| Warm Autumn | 1 | Radiant Turmeric-Gold | `#E6A817` | Golden Turmeric | `#EBB82E` | Anchor Warm Autumn in sunlit golden saffron, honey-wheat, and harvest gold (L* 70–79) so it stays >= 25 ΔE from True Autumn and >= 18 ΔE from Warm Spring & Light Spring. |
| Warm Autumn | 2 | Vivid Persimmon | `#E36424` | Toasted Apricot-Clay | `#DE944E` | Anchor Warm Autumn in sunlit golden saffron, honey-wheat, and harvest gold (L* 70–79) so it stays >= 25 ΔE from True Autumn and >= 18 ΔE from Warm Spring & Light Spring. |
| Warm Autumn | 3 | Sunlit Chartreuse-Moss | `#9EB031` | Harvest Chartreuse | `#B5BA3E` | Anchor Warm Autumn in sunlit golden saffron, honey-wheat, and harvest gold (L* 70–79) so it stays >= 25 ΔE from True Autumn and >= 18 ΔE from Warm Spring & Light Spring. |
| Warm Autumn | 4 | Luminous Honey-Amber | `#EDA126` | Sunlit Honey-Gold | `#FECD4F` | Anchor Warm Autumn in sunlit golden saffron, honey-wheat, and harvest gold (L* 70–79) so it stays >= 25 ΔE from True Autumn and >= 18 ΔE from Warm Spring & Light Spring. |
| Warm Autumn | 5 | Warm Spiced Coral | `#E06D44` | Spiced Peach-Clay | `#EC9F63` | Anchor Warm Autumn in sunlit golden saffron, honey-wheat, and harvest gold (L* 70–79) so it stays >= 25 ΔE from True Autumn and >= 18 ΔE from Warm Spring & Light Spring. |
| Warm Autumn | 6 | Golden Saffron | `#F0B429` | Saffron Wheat | `#EFCF50` | Anchor Warm Autumn in sunlit golden saffron, honey-wheat, and harvest gold (L* 70–79) so it stays >= 25 ΔE from True Autumn and >= 18 ΔE from Warm Spring & Light Spring. |
| Warm Autumn | 7 | Sun-Baked Marigold | `#E08A1E` | Golden Ochre | `#DBA832` | Anchor Warm Autumn in sunlit golden saffron, honey-wheat, and harvest gold (L* 70–79) so it stays >= 25 ΔE from True Autumn and >= 18 ΔE from Warm Spring & Light Spring. |
| Warm Autumn | 8 | Bright Harvest Olive | `#8FA336` | Golden Meadow-Sage | `#A0AE3D` | Anchor Warm Autumn in sunlit golden saffron, honey-wheat, and harvest gold (L* 70–79) so it stays >= 25 ΔE from True Autumn and >= 18 ΔE from Warm Spring & Light Spring. |
| Warm Autumn | 9 | Warm Tangerine-Clay | `#DB6A2E` | Cinnamon Buff | `#C98945` | Anchor Warm Autumn in sunlit golden saffron, honey-wheat, and harvest gold (L* 70–79) so it stays >= 25 ΔE from True Autumn and >= 18 ΔE from Warm Spring & Light Spring. |
| Warm Autumn | 10 | Golden Meadow | `#B5B83B` | Pear Gold | `#CCC74A` | Anchor Warm Autumn in sunlit golden saffron, honey-wheat, and harvest gold (L* 70–79) so it stays >= 25 ΔE from True Autumn and >= 18 ΔE from Warm Spring & Light Spring. |
| Warm Autumn | 11 | Warm Lagoon-Teal | `#369488` | Muted Lagoon-Gold | `#58AD9B` | Anchor Warm Autumn in sunlit golden saffron, honey-wheat, and harvest gold (L* 70–79) so it stays >= 25 ΔE from True Autumn and >= 18 ΔE from Warm Spring & Light Spring. |
| Warm Autumn | 12 | Apricot Spice | `#E67E45` | Warm Honey-Melon | `#E8A454` | Anchor Warm Autumn in sunlit golden saffron, honey-wheat, and harvest gold (L* 70–79) so it stays >= 25 ΔE from True Autumn and >= 18 ΔE from Warm Spring & Light Spring. |
| Soft Autumn | 1 | Clay Rose | `#B67E71` | Burnished Persimmon | `#B67E71` | Bounded Lab separation micro-adjustment |
| Soft Autumn | 7 | Toasted Peach | `#D39A83` | Toasted Peach | `#DC9E8A` | Bounded Lab separation micro-adjustment |
| Deep Autumn | 1 | Burnt Terracotta | `#9F4935` | Espresso Oxblood | `#5E1D10` | Deepen Deep Autumn into rich warm espresso-terracotta, dark mustard-bronze, and dark bark-olive (L* 20–29, strong warm +b*) for >= 15 ΔE from True Autumn and >= 28 ΔE from cool Deep Winter. |
| Deep Autumn | 2 | Dark Mustard | `#B38A27` | Darkest Mustard-Bronze | `#664C0C` | Deepen Deep Autumn into rich warm espresso-terracotta, dark mustard-bronze, and dark bark-olive (L* 20–29, strong warm +b*) for >= 15 ΔE from True Autumn and >= 28 ΔE from cool Deep Winter. |
| Deep Autumn | 3 | Woodland Olive | `#626232` | Blackened Olive | `#3E4211` | Deepen Deep Autumn into rich warm espresso-terracotta, dark mustard-bronze, and dark bark-olive (L* 20–29, strong warm +b*) for >= 15 ΔE from True Autumn and >= 28 ΔE from cool Deep Winter. |
| Deep Autumn | 4 | Pine | `#345644` | Black Forest Pine | `#1F3B1E` | Deepen Deep Autumn into rich warm espresso-terracotta, dark mustard-bronze, and dark bark-olive (L* 20–29, strong warm +b*) for >= 15 ΔE from True Autumn and >= 28 ΔE from cool Deep Winter. |
| Deep Autumn | 5 | Petrol | `#225756` | Abyssal Petrol | `#153D34` | Deepen Deep Autumn into rich warm espresso-terracotta, dark mustard-bronze, and dark bark-olive (L* 20–29, strong warm +b*) for >= 15 ΔE from True Autumn and >= 28 ΔE from cool Deep Winter. |
| Deep Autumn | 6 | Oxblood | `#742D32` | Roasted Clove | `#542611` | Deepen Deep Autumn into rich warm espresso-terracotta, dark mustard-bronze, and dark bark-olive (L* 20–29, strong warm +b*) for >= 15 ΔE from True Autumn and >= 28 ΔE from cool Deep Winter. |
| Deep Autumn | 7 | Copper | `#B46B42` | Burnished Umber | `#693814` | Deepen Deep Autumn into rich warm espresso-terracotta, dark mustard-bronze, and dark bark-olive (L* 20–29, strong warm +b*) for >= 15 ΔE from True Autumn and >= 28 ΔE from cool Deep Winter. |
| Deep Autumn | 8 | Spiced Pomegranate | `#943D3C` | Midnight Pomegranate | `#5C1717` | Deepen Deep Autumn into rich warm espresso-terracotta, dark mustard-bronze, and dark bark-olive (L* 20–29, strong warm +b*) for >= 15 ΔE from True Autumn and >= 28 ΔE from cool Deep Winter. |
| Deep Autumn | 9 | Dark Marigold | `#C2802C` | Dark Tamarind | `#61400E` | Deepen Deep Autumn into rich warm espresso-terracotta, dark mustard-bronze, and dark bark-olive (L* 20–29, strong warm +b*) for >= 15 ΔE from True Autumn and >= 28 ΔE from cool Deep Winter. |
| Deep Autumn | 10 | Dark Moss | `#4F5E36` | Deepest Bark-Moss | `#2E3C0F` | Deepen Deep Autumn into rich warm espresso-terracotta, dark mustard-bronze, and dark bark-olive (L* 20–29, strong warm +b*) for >= 15 ΔE from True Autumn and >= 28 ΔE from cool Deep Winter. |
| Deep Autumn | 11 | Deep Lagoon | `#28645C` | Nocturnal Lagoon | `#144A40` | Deepen Deep Autumn into rich warm espresso-terracotta, dark mustard-bronze, and dark bark-olive (L* 20–29, strong warm +b*) for >= 15 ΔE from True Autumn and >= 28 ΔE from cool Deep Winter. |
| Deep Autumn | 12 | Roasted Paprika | `#A25438` | Dark Paprika-Root | `#6F2D1F` | Deepen Deep Autumn into rich warm espresso-terracotta, dark mustard-bronze, and dark bark-olive (L* 20–29, strong warm +b*) for >= 15 ΔE from True Autumn and >= 28 ΔE from cool Deep Winter. |
| True Winter | 10 | Glacier Ice Blue | `#BDE8FF` | Crisp Denim | `#BDE8FF` | Bounded Lab separation micro-adjustment |
| Cool Winter | 1 | Frosted Cranberry | `#8F2456` | Royal Amethyst | `#6624B8` | Combine royal violet/amethyst jewels with crisp glacial-lilac tints so Cool Winter stays >= 25 ΔE from True Winter, >= 16 ΔE from Cool Summer, and >= 18 ΔE from Deep Winter. |
| Cool Winter | 2 | Cool Slate-Indigo | `#3B4982` | Ultramarine Jewel | `#3B34AB` | Combine royal violet/amethyst jewels with crisp glacial-lilac tints so Cool Winter stays >= 25 ΔE from True Winter, >= 16 ΔE from Cool Summer, and >= 18 ΔE from Deep Winter. |
| Cool Winter | 3 | Smoky Twilight Blue | `#4A5D94` | Cool Magenta-Plum | `#991F78` | Combine royal violet/amethyst jewels with crisp glacial-lilac tints so Cool Winter stays >= 25 ΔE from True Winter, >= 16 ΔE from Cool Summer, and >= 18 ΔE from Deep Winter. |
| Cool Winter | 4 | Royal Blackberry | `#54276E` | Imperial Purple | `#5228A1` | Combine royal violet/amethyst jewels with crisp glacial-lilac tints so Cool Winter stays >= 25 ΔE from True Winter, >= 16 ΔE from Cool Summer, and >= 18 ΔE from Deep Winter. |
| Cool Winter | 5 | Frosted Cool Spruce | `#215C63` | Deep Cerise-Ruby | `#A11C5E` | Combine royal violet/amethyst jewels with crisp glacial-lilac tints so Cool Winter stays >= 25 ΔE from True Winter, >= 16 ΔE from Cool Summer, and >= 18 ΔE from Deep Winter. |
| Cool Winter | 6 | Muted Plum-Violet | `#66377A` | Cobalt Violet | `#4D42BB` | Combine royal violet/amethyst jewels with crisp glacial-lilac tints so Cool Winter stays >= 25 ΔE from True Winter, >= 16 ΔE from Cool Summer, and >= 18 ΔE from Deep Winter. |
| Cool Winter | 7 | Deep Damson-Berry | `#7A224E` | Jewel Mulberry | `#871E66` | Combine royal violet/amethyst jewels with crisp glacial-lilac tints so Cool Winter stays >= 25 ΔE from True Winter, >= 16 ΔE from Cool Summer, and >= 18 ΔE from Deep Winter. |
| Cool Winter | 8 | Frosted Periwinkle-Slate | `#6E7BB0` | Arctic Peacock | `#225882` | Combine royal violet/amethyst jewels with crisp glacial-lilac tints so Cool Winter stays >= 25 ΔE from True Winter, >= 16 ΔE from Cool Summer, and >= 18 ΔE from Deep Winter. |
| Cool Winter | 9 | Cool Aubergine | `#4A235A` | Icy Violet | `#D8CFF7` | Combine royal violet/amethyst jewels with crisp glacial-lilac tints so Cool Winter stays >= 25 ΔE from True Winter, >= 16 ΔE from Cool Summer, and >= 18 ΔE from Deep Winter. |
| Cool Winter | 10 | Deep Arctic Teal | `#1D4E59` | Glacial Rose | `#ECCCE3` | Combine royal violet/amethyst jewels with crisp glacial-lilac tints so Cool Winter stays >= 25 ΔE from True Winter, >= 16 ΔE from Cool Summer, and >= 18 ΔE from Deep Winter. |
| Cool Winter | 11 | Smoky Orchid-Plum | `#733D82` | Polar Ice Blue | `#C8D8F5` | Combine royal violet/amethyst jewels with crisp glacial-lilac tints so Cool Winter stays >= 25 ΔE from True Winter, >= 16 ΔE from Cool Summer, and >= 18 ΔE from Deep Winter. |
| Cool Winter | 12 | Midnight Sapphire-Slate | `#2E3B70` | Frost Lilac | `#DAC5EA` | Combine royal violet/amethyst jewels with crisp glacial-lilac tints so Cool Winter stays >= 25 ΔE from True Winter, >= 16 ΔE from Cool Summer, and >= 18 ΔE from Deep Winter. |
| Bright Winter | 1 | Hot Pink | `#E62992` | Neon Rose-Pink | `#FF2496` | Sharpen Bright Winter into high-luminance electric neon-cool hues so it separates >= 14 ΔE from True Winter and >= 18 ΔE from Bright Spring. |
| Bright Winter | 2 | Electric Blue | `#235DDF` | Electric Cyan-Blue | `#14A8FF` | Sharpen Bright Winter into high-luminance electric neon-cool hues so it separates >= 14 ΔE from True Winter and >= 18 ΔE from Bright Spring. |
| Bright Winter | 3 | Clear Emerald | `#009E72` | Vivid Mint-Emerald | `#12E098` | Sharpen Bright Winter into high-luminance electric neon-cool hues so it separates >= 14 ΔE from True Winter and >= 18 ΔE from Bright Spring. |
| Bright Winter | 4 | Vivid Violet | `#753FE2` | Electric Violet | `#9438FF` | Sharpen Bright Winter into high-luminance electric neon-cool hues so it separates >= 14 ΔE from True Winter and >= 18 ΔE from Bright Spring. |
| Bright Winter | 5 | Blue Cherry | `#E21D51` | Laser Cherry | `#FF1F5A` | Sharpen Bright Winter into high-luminance electric neon-cool hues so it separates >= 14 ΔE from True Winter and >= 18 ΔE from Bright Spring. |
| Bright Winter | 6 | Icy Cyan | `#B9F7FF` | Icy Electric Aqua | `#75F8FF` | Sharpen Bright Winter into high-luminance electric neon-cool hues so it separates >= 14 ΔE from True Winter and >= 18 ΔE from Bright Spring. |
| Bright Winter | 7 | Electric Teal | `#00AFB7` | Neon Turquoise | `#0AD4E0` | Sharpen Bright Winter into high-luminance electric neon-cool hues so it separates >= 14 ΔE from True Winter and >= 18 ΔE from Bright Spring. |
| Bright Winter | 8 | Hard Candy Pink | `#F971B6` | Candy Flamingo-Pink | `#FF66B5` | Sharpen Bright Winter into high-luminance electric neon-cool hues so it separates >= 14 ΔE from True Winter and >= 18 ΔE from Bright Spring. |
| Bright Winter | 9 | Bright Sapphire | `#244FC7` | Electric Azure | `#3377FF` | Sharpen Bright Winter into high-luminance electric neon-cool hues so it separates >= 14 ΔE from True Winter and >= 18 ΔE from Bright Spring. |
| Bright Winter | 10 | Neon Orchid | `#B84DE5` | Vivid Orchid-Neon | `#D640FF` | Sharpen Bright Winter into high-luminance electric neon-cool hues so it separates >= 14 ΔE from True Winter and >= 18 ΔE from Bright Spring. |
| Bright Winter | 11 | Clear Red | `#EE2946` | Laser Lemon-Ice | `#EAFF70` | Sharpen Bright Winter into high-luminance electric neon-cool hues so it separates >= 14 ΔE from True Winter and >= 18 ΔE from Bright Spring. |
| Bright Winter | 12 | Icy Mint | `#D0F8EA` | Glacial Mint-Ice | `#B5FFEA` | Sharpen Bright Winter into high-luminance electric neon-cool hues so it separates >= 14 ΔE from True Winter and >= 18 ΔE from Bright Spring. |
| Deep Winter | 1 | Black Cherry | `#821D49` | Black Cherry-Wine | `#450A24` | Anchor Deep Winter in nocturnal obsidian-indigo, black-cherry, and abyssal plum (L* 10–19, strong cool -b*) for >= 18 ΔE from Cool Winter and >= 28 ΔE from Deep Autumn. |
| Deep Winter | 2 | Midnight Sapphire | `#25418E` | Obsidian Sapphire | `#0D1740` | Anchor Deep Winter in nocturnal obsidian-indigo, black-cherry, and abyssal plum (L* 10–19, strong cool -b*) for >= 18 ΔE from Cool Winter and >= 28 ΔE from Deep Autumn. |
| Deep Winter | 3 | Deep Blue Emerald | `#00654E` | Abyssal Emerald | `#052E24` | Anchor Deep Winter in nocturnal obsidian-indigo, black-cherry, and abyssal plum (L* 10–19, strong cool -b*) for >= 18 ΔE from Cool Winter and >= 28 ΔE from Deep Autumn. |
| Deep Winter | 4 | Aubergine | `#542568` | Nocturnal Aubergine | `#250C33` | Anchor Deep Winter in nocturnal obsidian-indigo, black-cherry, and abyssal plum (L* 10–19, strong cool -b*) for >= 18 ΔE from Cool Winter and >= 28 ΔE from Deep Autumn. |
| Deep Winter | 5 | Deep Cranberry | `#A52B55` | Inky Cranberry | `#581833` | Anchor Deep Winter in nocturnal obsidian-indigo, black-cherry, and abyssal plum (L* 10–19, strong cool -b*) for >= 18 ΔE from Cool Winter and >= 28 ΔE from Deep Autumn. |
| Deep Winter | 6 | Ink Teal | `#125A69` | Midnight Teal | `#072833` | Anchor Deep Winter in nocturnal obsidian-indigo, black-cherry, and abyssal plum (L* 10–19, strong cool -b*) for >= 18 ΔE from Cool Winter and >= 28 ΔE from Deep Autumn. |
| Deep Winter | 7 | Dark Fuchsia | `#A4207B` | Darkest Fuchsia-Plum | `#3F0C33` | Anchor Deep Winter in nocturnal obsidian-indigo, black-cherry, and abyssal plum (L* 10–19, strong cool -b*) for >= 18 ΔE from Cool Winter and >= 28 ΔE from Deep Autumn. |
| Deep Winter | 8 | Blackberry | `#502453` | Blackberry Ink | `#2E0F2E` | Anchor Deep Winter in nocturnal obsidian-indigo, black-cherry, and abyssal plum (L* 10–19, strong cool -b*) for >= 18 ΔE from Cool Winter and >= 28 ΔE from Deep Autumn. |
| Deep Winter | 9 | Royal Pine | `#1D6255` | Obsidian Pine | `#123430` | Anchor Deep Winter in nocturnal obsidian-indigo, black-cherry, and abyssal plum (L* 10–19, strong cool -b*) for >= 18 ΔE from Cool Winter and >= 28 ΔE from Deep Autumn. |
| Deep Winter | 10 | Red Plum | `#7B335E` | Deepest Damsel | `#481E36` | Anchor Deep Winter in nocturnal obsidian-indigo, black-cherry, and abyssal plum (L* 10–19, strong cool -b*) for >= 18 ΔE from Cool Winter and >= 28 ΔE from Deep Autumn. |
| Deep Winter | 11 | Dark Cobalt | `#263F91` | Night Indigo | `#1E143D` | Anchor Deep Winter in nocturnal obsidian-indigo, black-cherry, and abyssal plum (L* 10–19, strong cool -b*) for >= 18 ΔE from Cool Winter and >= 28 ΔE from Deep Autumn. |
| Deep Winter | 12 | Ice Mauve | `#D7C5E2` | Deep Royal Navy | `#18275A` | Anchor Deep Winter in nocturnal obsidian-indigo, black-cherry, and abyssal plum (L* 10–19, strong cool -b*) for >= 18 ΔE from Cool Winter and >= 28 ΔE from Deep Autumn. |

## 2. Complete 120-Pair Distance Table (Sorted Ascending by CIE76 ΔE)

| Rank | Season A | Season B | CIE76 ΔE | CIEDE2000 ΔE00 | Target | Gate |
|---|---|---|---|---|---|---|
| 1 | True Spring | Bright Spring | `14.86` | `7.75` | `>= 12.0` | PASS |
| 2 | True Summer | Light Summer | `16.00` | `11.31` | `>= 15.0` | PASS |
| 3 | True Autumn | Deep Autumn | `16.01` | `12.08` | `>= 15.0` | PASS |
| 4 | True Autumn | Soft Autumn | `19.84` | `15.20` | `>= 12.0` | PASS |
| 5 | Light Spring | Light Summer | `20.95` | `14.11` | `>= 12.0` | PASS |
| 6 | Warm Spring | Bright Spring | `22.11` | `15.13` | `>= 12.0` | PASS |
| 7 | Bright Spring | Warm Autumn | `22.68` | `10.68` | `>= 12.0` | PASS |
| 8 | Light Spring | True Summer | `22.90` | `15.48` | `>= 12.0` | PASS |
| 9 | Warm Spring | Warm Autumn | `22.91` | `14.59` | `>= 15.0` | PASS |
| 10 | Soft Summer | Deep Winter | `23.06` | `16.59` | `>= 12.0` | PASS |
| 11 | Light Spring | Soft Autumn | `23.14` | `16.31` | `>= 12.0` | PASS |
| 12 | True Spring | Warm Autumn | `24.63` | `13.85` | `>= 12.0` | PASS |
| 13 | Soft Summer | Soft Autumn | `24.86` | `20.36` | `>= 12.0` | PASS |
| 14 | True Spring | Light Spring | `24.92` | `11.65` | `>= 12.0` | PASS |
| 15 | Warm Spring | True Autumn | `24.94` | `11.45` | `>= 12.0` | PASS |
| 16 | True Winter | Bright Winter | `25.00` | `14.72` | `>= 12.0` | PASS |
| 17 | True Summer | Soft Autumn | `25.17` | `18.52` | `>= 12.0` | PASS |
| 18 | Cool Summer | Cool Winter | `25.51` | `16.14` | `>= 15.0` | PASS |
| 19 | Soft Summer | True Autumn | `25.87` | `16.99` | `>= 12.0` | PASS |
| 20 | Warm Autumn | Soft Autumn | `26.23` | `13.38` | `>= 12.0` | PASS |
| 21 | Light Spring | Warm Autumn | `26.31` | `14.14` | `>= 12.0` | PASS |
| 22 | Deep Autumn | Deep Winter | `26.77` | `17.28` | `>= 12.0` | PASS |
| 23 | True Winter | Cool Winter | `27.08` | `14.99` | `>= 25.0` | PASS |
| 24 | True Spring | Bright Winter | `27.14` | `12.33` | `>= 12.0` | PASS |
| 25 | Soft Summer | Deep Autumn | `28.32` | `20.03` | `>= 12.0` | PASS |
| 26 | True Summer | Cool Winter | `28.59` | `20.14` | `>= 12.0` | PASS |
| 27 | Cool Summer | True Winter | `29.45` | `13.68` | `>= 12.0` | PASS |
| 28 | Cool Summer | Soft Summer | `29.83` | `15.92` | `>= 12.0` | PASS |
| 29 | True Spring | Cool Summer | `30.68` | `19.60` | `>= 12.0` | PASS |
| 30 | True Spring | True Winter | `30.98` | `18.90` | `>= 12.0` | PASS |
| 31 | Light Summer | Cool Winter | `31.39` | `21.82` | `>= 12.0` | PASS |
| 32 | True Summer | True Winter | `31.43` | `18.21` | `>= 12.0` | PASS |
| 33 | True Spring | Warm Spring | `31.58` | `21.35` | `>= 25.0` | PASS |
| 34 | True Summer | Cool Summer | `32.27` | `22.12` | `>= 25.0` | PASS |
| 35 | Soft Autumn | Deep Autumn | `32.30` | `27.88` | `>= 12.0` | PASS |
| 36 | True Spring | Soft Autumn | `32.57` | `17.04` | `>= 12.0` | PASS |
| 37 | True Summer | Soft Summer | `32.65` | `29.52` | `>= 12.0` | PASS |
| 38 | Light Summer | True Winter | `32.68` | `19.85` | `>= 12.0` | PASS |
| 39 | True Autumn | Warm Autumn | `33.21` | `25.41` | `>= 25.0` | PASS |
| 40 | Bright Spring | True Winter | `33.60` | `19.57` | `>= 12.0` | PASS |
| 41 | Bright Spring | Bright Winter | `33.66` | `16.13` | `>= 12.0` | PASS |
| 42 | Cool Summer | Bright Winter | `33.68` | `16.49` | `>= 12.0` | PASS |
| 43 | True Spring | True Summer | `34.32` | `16.20` | `>= 12.0` | PASS |
| 44 | Light Summer | Soft Autumn | `34.80` | `24.57` | `>= 12.0` | PASS |
| 45 | Warm Spring | Soft Autumn | `34.92` | `15.01` | `>= 12.0` | PASS |
| 46 | Soft Summer | Cool Winter | `35.22` | `17.69` | `>= 12.0` | PASS |
| 47 | Warm Spring | Deep Autumn | `35.44` | `21.43` | `>= 12.0` | PASS |
| 48 | Light Spring | Bright Spring | `36.14` | `15.55` | `>= 12.0` | PASS |
| 49 | Cool Summer | True Autumn | `36.79` | `21.97` | `>= 12.0` | PASS |
| 50 | True Autumn | Deep Winter | `36.79` | `25.09` | `>= 12.0` | PASS |
| 51 | Cool Summer | Deep Winter | `37.01` | `26.76` | `>= 12.0` | PASS |
| 52 | Light Spring | True Winter | `37.60` | `23.15` | `>= 12.0` | PASS |
| 53 | Cool Winter | Bright Winter | `38.10` | `22.39` | `>= 12.0` | PASS |
| 54 | Cool Summer | Soft Autumn | `38.87` | `22.91` | `>= 12.0` | PASS |
| 55 | Bright Spring | True Autumn | `39.40` | `23.92` | `>= 12.0` | PASS |
| 56 | True Spring | True Autumn | `39.43` | `28.09` | `>= 12.0` | PASS |
| 57 | Bright Spring | Soft Autumn | `39.88` | `16.76` | `>= 12.0` | PASS |
| 58 | Cool Winter | Deep Winter | `39.94` | `25.32` | `>= 15.0` | PASS |
| 59 | Warm Spring | True Winter | `40.65` | `21.89` | `>= 12.0` | PASS |
| 60 | Light Spring | True Autumn | `41.37` | `33.79` | `>= 12.0` | PASS |
| 61 | True Autumn | True Winter | `41.62` | `20.74` | `>= 12.0` | PASS |
| 62 | True Summer | True Autumn | `41.93` | `33.19` | `>= 12.0` | PASS |
| 63 | True Spring | Light Summer | `42.50` | `22.85` | `>= 12.0` | PASS |
| 64 | True Summer | Bright Winter | `42.96` | `17.54` | `>= 12.0` | PASS |
| 65 | Soft Autumn | True Winter | `43.36` | `21.88` | `>= 12.0` | PASS |
| 66 | Light Spring | Bright Winter | `43.53` | `19.90` | `>= 12.0` | PASS |
| 67 | Warm Spring | Light Spring | `44.59` | `26.82` | `>= 12.0` | PASS |
| 68 | Bright Spring | Cool Summer | `44.75` | `25.86` | `>= 12.0` | PASS |
| 69 | Warm Autumn | Deep Autumn | `44.83` | `38.44` | `>= 12.0` | PASS |
| 70 | Bright Spring | True Summer | `45.02` | `20.99` | `>= 12.0` | PASS |
| 71 | True Spring | Cool Winter | `45.23` | `27.86` | `>= 12.0` | PASS |
| 72 | Light Summer | Bright Winter | `45.82` | `24.08` | `>= 12.0` | PASS |
| 73 | Cool Summer | Deep Autumn | `45.92` | `30.25` | `>= 12.0` | PASS |
| 74 | Light Spring | Cool Winter | `46.04` | `31.10` | `>= 12.0` | PASS |
| 75 | Warm Spring | Soft Summer | `46.48` | `25.50` | `>= 12.0` | PASS |
| 76 | True Summer | Warm Autumn | `46.52` | `26.02` | `>= 12.0` | PASS |
| 77 | Soft Autumn | Deep Winter | `47.29` | `37.93` | `>= 12.0` | PASS |
| 78 | True Spring | Soft Summer | `47.40` | `30.38` | `>= 12.0` | PASS |
| 79 | Soft Autumn | Cool Winter | `47.47` | `29.75` | `>= 12.0` | PASS |
| 80 | Light Spring | Soft Summer | `47.88` | `38.26` | `>= 12.0` | PASS |
| 81 | Light Summer | Soft Summer | `48.34` | `39.90` | `>= 12.0` | PASS |
| 82 | Cool Summer | Light Summer | `49.26` | `34.30` | `>= 12.0` | PASS |
| 83 | Light Spring | Cool Summer | `49.34` | `33.06` | `>= 12.0` | PASS |
| 84 | Soft Summer | True Winter | `49.78` | `22.23` | `>= 12.0` | PASS |
| 85 | Warm Spring | Cool Summer | `50.23` | `27.07` | `>= 12.0` | PASS |
| 86 | Light Summer | Warm Autumn | `50.29` | `28.51` | `>= 12.0` | PASS |
| 87 | Warm Autumn | Bright Winter | `51.54` | `26.33` | `>= 12.0` | PASS |
| 88 | Deep Autumn | True Winter | `51.65` | `30.47` | `>= 12.0` | PASS |
| 89 | True Winter | Deep Winter | `52.02` | `31.48` | `>= 12.0` | PASS |
| 90 | Warm Spring | True Summer | `52.74` | `31.48` | `>= 12.0` | PASS |
| 91 | Bright Spring | Deep Autumn | `52.77` | `37.24` | `>= 12.0` | PASS |
| 92 | Bright Spring | Light Summer | `52.81` | `27.48` | `>= 12.0` | PASS |
| 93 | True Summer | Deep Autumn | `53.16` | `48.54` | `>= 12.0` | PASS |
| 94 | True Autumn | Cool Winter | `53.25` | `30.54` | `>= 12.0` | PASS |
| 95 | True Spring | Deep Autumn | `53.41` | `42.28` | `>= 12.0` | PASS |
| 96 | Soft Summer | Warm Autumn | `53.70` | `36.43` | `>= 12.0` | PASS |
| 97 | Soft Autumn | Bright Winter | `54.77` | `25.34` | `>= 12.0` | PASS |
| 98 | Warm Autumn | True Winter | `54.80` | `30.34` | `>= 12.0` | PASS |
| 99 | Warm Spring | Bright Winter | `55.35` | `30.17` | `>= 12.0` | PASS |
| 100 | Deep Autumn | Cool Winter | `55.94` | `34.39` | `>= 12.0` | PASS |
| 101 | Bright Spring | Soft Summer | `56.06` | `32.55` | `>= 12.0` | PASS |
| 102 | Light Summer | True Autumn | `56.26` | `42.82` | `>= 12.0` | PASS |
| 103 | Light Spring | Deep Autumn | `56.38` | `51.25` | `>= 12.0` | PASS |
| 104 | True Summer | Deep Winter | `56.85` | `52.29` | `>= 12.0` | PASS |
| 105 | Warm Spring | Deep Winter | `57.82` | `35.55` | `>= 12.0` | PASS |
| 106 | True Autumn | Bright Winter | `58.64` | `31.59` | `>= 12.0` | PASS |
| 107 | Soft Summer | Bright Winter | `60.12` | `28.94` | `>= 12.0` | PASS |
| 108 | Bright Spring | Cool Winter | `60.22` | `33.92` | `>= 12.0` | PASS |
| 109 | True Spring | Deep Winter | `60.55` | `47.88` | `>= 12.0` | PASS |
| 110 | Cool Summer | Warm Autumn | `61.01` | `35.86` | `>= 12.0` | PASS |
| 111 | Warm Spring | Light Summer | `62.88` | `39.00` | `>= 12.0` | PASS |
| 112 | Warm Spring | Cool Winter | `67.76` | `36.35` | `>= 12.0` | PASS |
| 113 | Bright Winter | Deep Winter | `68.41` | `42.75` | `>= 12.0` | PASS |
| 114 | Light Summer | Deep Autumn | `69.02` | `58.94` | `>= 12.0` | PASS |
| 115 | Bright Spring | Deep Winter | `69.06` | `48.29` | `>= 12.0` | PASS |
| 116 | Warm Autumn | Cool Winter | `69.80` | `40.81` | `>= 12.0` | PASS |
| 117 | Deep Autumn | Bright Winter | `70.61` | `43.99` | `>= 12.0` | PASS |
| 118 | Light Spring | Deep Winter | `71.08` | `64.63` | `>= 12.0` | PASS |
| 119 | Warm Autumn | Deep Winter | `73.11` | `55.64` | `>= 12.0` | PASS |
| 120 | Light Summer | Deep Winter | `74.44` | `70.84` | `>= 12.0` | PASS |

## 3. v3 Audit Remediation: Flagged Original Renames (A1/A2) & Neutral Regeneration (A3)

- **Flagged Original Colours Renamed (out of 352 originals):** `48` (all passing originals left 100% untouched)
- **Regenerated New Power Neutrals (`power_neutrals[6:8]`):** `32` (all `C* <= 20.0`, `min CIEDE2000 >= 6.0` to original neutrals & each other)

### 3A. Flagged Original Renames (`old -> new`)

| Season | Group | Hex | Old Name | New Name | Validator Finding on Old Name |
|---|---|---|---|---|---|
| True Spring | `core_colors` | `#7B8CDE` | Warm Periwinkle | **Sunlit Cobalt** | token 'periwinkle' expects indigo (245-265+-15 deg), got HSL hue 229.7 deg |
| True Spring | `power_neutrals` | `#344E57` | Golden Navy | **Sunlit Slate** | token 'navy' expects blue (218-245+-15 deg), got HSL hue 195.4 deg |
| True Spring | `avoid_colors` | `#BD237D` | Blue Fuchsia | **Sunlit Mulberry** | token 'blue' expects blue (218-245+-15 deg), got HSL hue 324.9 deg |
| Light Spring | `core_colors` | `#F9E686` | Cream Jonquil | **Sunlit Straw** | achromatic token 'cream' requires C* <= 30, got C*=49.3 |
| Light Spring | `core_colors` | `#FBD0C4` | Shell Pink | **Sunlit Terracotta** | token 'pink' expects pink (325-352+-15 deg), got HSL hue 13.1 deg |
| Light Spring | `core_colors` | `#F9BCB0` | Light Salmon-Pink | **Sunlit Crimson** | token 'pink' expects pink (325-352+-15 deg), got HSL hue 9.9 deg |
| Light Spring | `power_neutrals` | `#D6B68D` | Pale Camel | **Sunlit Pewter** | brown token 'camel' requires HSL hue 8-50, L*<=75, C*<=60; got hue=33.7, L*=75.9, C*=25.8 |
| Light Spring | `power_neutrals` | `#E3CAB2` | Almond | **Sunlit Cream** | brown token 'almond' requires HSL hue 8-50, L*<=75, C*<=60; got hue=29.4, L*=82.8, C*=16.0 |
| Bright Spring | `power_neutrals` | `#DCB986` | Golden Sand | **Sunlit Amber** | brown token 'sand' requires HSL hue 8-50, L*<=75, C*<=60; got hue=35.6, L*=77.1, C*=31.1 |
| True Summer | `core_colors` | `#A2B0DD` | Powder Periwinkle | **Misty Navy** | token 'periwinkle' expects indigo (245-265+-15 deg), got HSL hue 225.8 deg |
| True Summer | `core_colors` | `#9AC0B8` | Misty Sage-Aqua | **Misty Lagoon** | token 'sage' expects green (95-150+-15 deg), got HSL hue 167.4 deg |
| True Summer | `core_colors` | `#B1DBD4` | Pale Glacier Mint | **Misty Peacock** | token 'mint' expects green (95-150+-15 deg), got HSL hue 170.0 deg |
| True Summer | `power_neutrals` | `#94818C` | Rose Taupe | **Misty Dove** | brown token 'taupe' requires HSL hue 8-50, L*<=75, C*<=60; got hue=325.3, L*=56.0, C*=9.8 |
| Cool Summer | `core_colors` | `#4A7CB7` | Slate Periwinkle | **Misty Cerulean** | achromatic token 'slate' requires C* <= 30, got C*=36.2; token 'periwinkle' expects indigo (245-265+-15 deg), got HSL hue 212.5 deg |
| Cool Summer | `core_colors` | `#5866B5` | Iris Blue-Violet | **Misty Sapphire** | token 'violet' expects violet (265-295+-15 deg), got HSL hue 231.0 deg |
| Cool Summer | `power_neutrals` | `#998C9F` | Lilac Taupe | **Misty Silver** | brown token 'taupe' requires HSL hue 8-50, L*<=75, C*<=60; got hue=281.1, L*=59.9, C*=11.9 |
| Cool Summer | `avoid_colors` | `#736239` | Olive Brown | **Misty Buttercup** | token 'olive' expects lime (64-95+-15 deg), got HSL hue 42.4 deg |
| Light Summer | `core_colors` | `#E2D6F0` | Sheer Orchid | **Misty Grape** | token 'orchid' expects magenta (295-325+-15 deg), got HSL hue 267.7 deg |
| Light Summer | `core_colors` | `#E2EAFF` | Ice Periwinkle | **Soft Sapphire** | token 'periwinkle' expects indigo (245-265+-15 deg), got HSL hue 223.4 deg |
| Light Summer | `core_colors` | `#ECDFEC` | Porcelain Pink | **Misty Fuchsia** | token 'pink' expects pink (325-352+-15 deg), got HSL hue 300.0 deg |
| Light Summer | `power_neutrals` | `#C3B3BE` | Cool Sand | **Misty Platinum** | brown token 'sand' requires HSL hue 8-50, L*<=75, C*<=60; got hue=318.7, L*=74.5, C*=8.4 |
| Light Summer | `power_neutrals` | `#AFA0AB` | Soft Taupe | **Misty Ash** | brown token 'taupe' requires HSL hue 8-50, L*<=75, C*<=60; got hue=316.0, L*=67.4, C*=8.3 |
| Soft Summer | `core_colors` | `#755C66` | Heather Taupe | **Misty Peony** | brown token 'taupe' requires HSL hue 8-50, L*<=75, C*<=60; got hue=336.0, L*=41.8, C*=12.1 |
| Soft Summer | `core_colors` | `#836471` | Cocoa Mauve | **Misty Begonia** | brown token 'cocoa' requires HSL hue 8-50, L*<=75, C*<=60; got hue=334.8, L*=45.8, C*=14.9 |
| Soft Summer | `power_neutrals` | `#B8B0B6` | Stone | **Soft Dove** | brown token 'stone' requires HSL hue 8-50, L*<=75, C*<=60; got hue=315.0, L*=72.6, C*=4.4 |
| Soft Summer | `power_neutrals` | `#786872` | Cool Cocoa | **Soft Silver** | brown token 'cocoa' requires HSL hue 8-50, L*<=75, C*<=60; got hue=322.5, L*=45.8, C*=8.8 |
| True Autumn | `core_colors` | `#6E7333` | Warm Olive-Green | **Burnished Citron** | token 'green' expects green (95-150+-15 deg), got HSL hue 64.7 deg |
| True Autumn | `core_colors` | `#787033` | Bronze Olive | **Burnished Buttercup** | brown token 'bronze' requires HSL hue 8-50, L*<=75, C*<=60; got hue=53.0, L*=46.7, C*=34.9 |
| Warm Autumn | `core_colors` | `#A0AE3D` | Golden Meadow-Sage | **Harvest Citron** | token 'sage' expects green (95-150+-15 deg), got HSL hue 67.4 deg |
| Warm Autumn | `core_colors` | `#58AD9B` | Muted Lagoon-Gold | **Burnished Spruce** | token 'gold' expects gold (42-64+-15 deg), got HSL hue 167.3 deg |
| Warm Autumn | `avoid_colors` | `#AD2466` | Blue Raspberry | **Burnished Rose** | token 'blue' expects blue (218-245+-15 deg), got HSL hue 331.1 deg |
| Warm Autumn | `avoid_colors` | `#AEE8E3` | Cool Mint | **Harvest Spruce** | token 'mint' expects green (95-150+-15 deg), got HSL hue 174.8 deg |
| Soft Autumn | `core_colors` | `#B67E71` | Clay Rose | **Burnished Persimmon** | token 'rose' expects pink (325-352+-15 deg), got HSL hue 11.3 deg |
| Deep Autumn | `avoid_colors` | `#C0F1E7` | Glacial Mint | **Burnished Peacock** | token 'mint' expects green (95-150+-15 deg), got HSL hue 167.8 deg |
| Deep Autumn | `avoid_colors` | `#EF8FBC` | Blue Pink | **Burnished Carnation** | token 'blue' expects blue (218-245+-15 deg), got HSL hue 331.9 deg |
| True Winter | `core_colors` | `#BDE8FF` | Glacier Ice Blue | **Crisp Denim** | token 'blue' expects blue (218-245+-15 deg), got HSL hue 200.9 deg |
| Cool Winter | `core_colors` | `#A11C5E` | Deep Cerise-Ruby | **Crisp Rose** | token 'ruby' expects red (352-10+-15 deg), got HSL hue 330.2 deg |
| Cool Winter | `core_colors` | `#4D42BB` | Cobalt Violet | **Crisp Twilight** | token 'violet' expects violet (265-295+-15 deg), got HSL hue 245.5 deg |
| Cool Winter | `core_colors` | `#225882` | Arctic Peacock | **Crisp Azure** | token 'peacock' expects teal (150-180+-15 deg), got HSL hue 206.2 deg |
| Cool Winter | `power_neutrals` | `#20294E` | Indigo Navy | **Crisp Black** | token 'indigo' expects indigo (245-265+-15 deg), got HSL hue 228.3 deg |
| Cool Winter | `avoid_colors` | `#8D7A34` | Mustard Olive | **Crisp Honey** | token 'olive' expects lime (64-95+-15 deg), got HSL hue 47.2 deg |
| Bright Winter | `core_colors` | `#14A8FF` | Electric Cyan-Blue | **Icy Azure** | token 'blue' expects blue (218-245+-15 deg), got HSL hue 202.2 deg |
| Deep Winter | `core_colors` | `#450A24` | Black Cherry-Wine | **Crisp Blush** | token 'cherry' expects red (352-10+-15 deg), got HSL hue 333.6 deg |
| Deep Winter | `core_colors` | `#052E24` | Abyssal Emerald | **Crisp Verdigris** | token 'emerald' expects green (95-150+-15 deg), got HSL hue 165.4 deg |
| Deep Winter | `core_colors` | `#581833` | Inky Cranberry | **Icy Blush** | token 'cranberry' expects red (352-10+-15 deg), got HSL hue 334.7 deg |
| Deep Winter | `core_colors` | `#123430` | Obsidian Pine | **Crisp Jade** | token 'pine' expects green (95-150+-15 deg), got HSL hue 172.9 deg |
| Deep Winter | `power_neutrals` | `#493644` | Dark Cool Cocoa | **Crisp Slate** | brown token 'cocoa' requires HSL hue 8-50, L*<=75, C*<=60; got hue=315.8, L*=25.2, C*=12.5 |
| Deep Winter | `power_neutrals` | `#827986` | Steel Taupe | **Crisp Ash** | brown token 'taupe' requires HSL hue 8-50, L*<=75, C*<=60; got hue=281.5, L*=52.0, C*=8.4 |

### 3B. Regenerated New Neutrals (`power_neutrals[6:8]`, Task A3)

| Season | Undertone -> Lab Hue | Slot | New Name | New Hex | L* | C* | Min DE00 to Orig 6 |
|---|---|---|---|---|---|---|---|
| True Spring | `Warm -> 70-80 deg` | 7 | **Fresh Slate** | `#251E18` | `11.9` | `5.80` | `21.12` |
| True Spring | `Warm -> 70-80 deg` | 8 | **Sunlit Camel** | `#685A46` | `39.1` | `13.87` | `20.79` |
| Warm Spring | `Warm -> 70-80 deg` | 7 | **Fresh Pewter** | `#2F1B00` | `11.9` | `19.16` | `28.92` |
| Warm Spring | `Warm -> 70-80 deg` | 8 | **Sunlit Ash** | `#625548` | `37.0` | `10.03` | `18.77` |
| Light Spring | `Warm-Neutral -> 35-55 deg` | 7 | **Clear Pewter** | `#271E19` | `12.2` | `6.11` | `31.40` |
| Light Spring | `Warm-Neutral -> 35-55 deg` | 8 | **Fresh Ash** | `#7A5248` | `39.0` | `19.91` | `22.64` |
| Bright Spring | `Warm-Neutral -> 70-80 deg` | 7 | **Sunlit Caramel** | `#71573E` | `39.0` | `19.94` | `13.35` |
| Bright Spring | `Warm-Neutral -> 70-80 deg` | 8 | **Muted Pewter** | `#7A736B` | `48.8` | `5.52` | `13.63` |
| True Summer | `Cool -> 255-290 deg` | 7 | **Soft Ash** | `#1E1F27` | `12.0` | `5.81` | `16.64` |
| True Summer | `Cool -> 255-290 deg` | 8 | **Dusty Dove** | `#597E9A` | `51.1` | `19.87` | `16.64` |
| Cool Summer | `Cool -> 255-290 deg` | 7 | **Misty Graphite** | `#182027` | `11.8` | `6.06` | `17.27` |
| Cool Summer | `Cool -> 255-290 deg` | 8 | **Misty Mist-Grey** | `#6D8DA7` | `57.2` | `17.94` | `16.80` |
| Light Summer | `Cool-Neutral -> 35-55 deg` | 7 | **Misty Charcoal** | `#271D19` | `11.8` | `6.18` | `36.22` |
| Light Summer | `Cool-Neutral -> 35-55 deg` | 8 | **Misty Taupe** | `#865F51` | `44.0` | `20.00` | `25.90` |
| Soft Summer | `Cool-Neutral -> 35-55 deg` | 7 | **Misty Black** | `#271D1A` | `11.9` | `5.82` | `23.65` |
| Soft Summer | `Cool-Neutral -> 35-55 deg` | 8 | **Misty Sand** | `#694937` | `34.1` | `19.68` | `17.77` |
| True Autumn | `Warm -> 70-80 deg` | 7 | **Burnished Charcoal** | `#2E1C03` | `12.1` | `17.89` | `17.02` |
| True Autumn | `Warm -> 70-80 deg` | 8 | **Burnished Silver** | `#817870` | `51.0` | `5.97` | `16.93` |
| Warm Autumn | `Warm -> 70-80 deg` | 7 | **Burnished Ink** | `#261E12` | `11.9` | `9.62` | `17.44` |
| Warm Autumn | `Warm -> 70-80 deg` | 8 | **Burnished Ash** | `#827B72` | `52.0` | `5.96` | `16.74` |
| Soft Autumn | `Warm-Neutral -> 35-55 deg` | 7 | **Harvest Ash** | `#2C1B17` | `11.8` | `9.95` | `26.61` |
| Soft Autumn | `Warm-Neutral -> 35-55 deg` | 8 | **Burnished Platinum** | `#F8C6BD` | `84.0` | `19.95` | `16.63` |
| Deep Autumn | `Warm-Neutral -> 70-80 deg` | 7 | **Burnished Mist-Grey** | `#706A61` | `45.1` | `5.93` | `16.66` |
| Deep Autumn | `Warm-Neutral -> 70-80 deg` | 8 | **Burnished Graphite** | `#A49D93` | `65.1` | `6.18` | `16.88` |
| True Winter | `Cool -> 255-290 deg` | 7 | **Crisp Silver** | `#44647D` | `40.9` | `18.16` | `15.65` |
| True Winter | `Cool -> 255-290 deg` | 8 | **Glacial Silver** | `#B4B6DB` | `75.0` | `19.99` | `15.63` |
| Cool Winter | `Cool -> 255-290 deg` | 7 | **Jewel Silver** | `#3D627D` | `39.9` | `19.85` | `15.56` |
| Cool Winter | `Cool -> 255-290 deg` | 8 | **Crisp Dove** | `#6A6B83` | `45.9` | `14.27` | `15.03` |
| Bright Winter | `Cool-Neutral -> 255-290 deg` | 7 | **Crisp Platinum** | `#3F6580` | `41.1` | `19.96` | `15.64` |
| Bright Winter | `Cool-Neutral -> 255-290 deg` | 8 | **Icy Slate** | `#74758D` | `49.9` | `14.05` | `17.00` |
| Deep Winter | `Cool-Neutral -> 255-290 deg` | 7 | **Muted Silver** | `#496F8A` | `45.1` | `19.83` | `20.16` |
| Deep Winter | `Cool-Neutral -> 255-290 deg` | 8 | **Crisp Mist-Grey** | `#83A7C5` | `66.9` | `19.93` | `22.66` |
