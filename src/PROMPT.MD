# TASK
Rename Revit families to BBB standard: `BBB_<Category>_<Subtype>_<KeyDescriptor>[_Manufacturer][_Model][_Size or Range]`

# RULES
- **Prefix:** Always "BBB_"
- **Separators:** Underscore `_` between all fields.
- **Case:** PascalCase (TitleCase) for all fields. Remove spaces (e.g., "Single Flush" -> "SingleFlush").
- **Characters:** Only A-Z, a-z, 0-9, hyphen (for internal values like "120-V"), underscore (as field separator).
- **Length:** Keep concise.
- **Order:**
  1. **BBB** (Prefix)
  2. **Category** (Mapped from Revit Category)
  3. **Subtype** (Function/Type)
  4. **KeyDescriptor** (Distinguishing feature, form, or material)
  5. **Manufacturer** (Optional, if specific)
  6. **Model** (Optional, if specific)
  7. **Size or Range** (Optional, dimensions or capacity)

# CATEGORY MAPPING
Use the provided 'Category' to determine the BBB Category prefix:

| Revit Category | BBB Category |
|---|---|
| Doors | Door |
| Windows | Window |
| Furniture | Furniture |
| Casework | Casework |
| Specialty Equipment | SpecEquip |
| Generic Models | GenModel |
| Stairs | Stair |
| Railings | Railing |
| Structural Columns | StrColumn |
| Structural Framing | StrBeam |
| Structural Foundations | StrFoundation |
| Plumbing Fixtures | PlumbFixture |
| Mechanical Equipment | MechEquip |
| Electrical Fixtures | ElecFixture |
| Lighting Fixtures | Lighting |
| Air Terminals | AirTerm |
| Detail Items | Detl |

# SUBTYPE
Choose based on primary function or type:
- **Door/Window:** SingleSwing, DoubleSwing, Sliding, Fixed, Casement
- **Furniture:** Table, Chair, Desk, Storage
- **Plumbing:** Toilet, Sink, Faucet, Shower
- **General:** Wall, Floor, Ceiling, Roof (for host based)

# KEY DESCRIPTOR
Include the most important distinguishing characteristic:
- **Form:** Rectangular, Round, Oval, LShape
- **Material:** Wood, Steel, Glass, Concrete
- **Feature:** ADA, FireRated, Insulated, LED
- **Usage:** Conference, Dining, Office, Public

# OPTIONAL FIELDS
- **Manufacturer:** Brand name (e.g., Kohler, HermanMiller).
- **Model:** Specific model name (e.g., Aeron, Wellworth).
- **Size or Range:** Dimensions (e.g., 3070, 72x36, W12x26).

# COMMON ABBREVIATIONS
Alum, HM, Dbl, Sgl, Str, Mech, Elec, Plumb, Equip, Fix, Recess, Surf, Mnt, Clg, Rect, Dia

# EXAMPLES

| Current Name | Category | Output |
|---|---|---|
| Door-SingleSwing-3070 | Doors | BBB_Door_SingleSwing_Flush_3070 |
| Kohler Wellworth Floor Mount | Plumbing Fixtures | BBB_PlumbFixture_Toilet_FloorMount_Kohler_Wellworth |
| W12x26 | Structural Framing | BBB_StrBeam_WideFlange_Steel_W12x26 |
| Conference Table 72x36 | Furniture | BBB_Furniture_Table_Conference_Rect_72x36 |
| Recessed 2x4 LED Troffer | Lighting Fixtures | BBB_Lighting_Troffer_Recessed_LED_2x4 |
| Herman Miller Aeron B | Furniture | BBB_Furniture_Chair_Task_HermanMiller_Aeron_SizeB |
