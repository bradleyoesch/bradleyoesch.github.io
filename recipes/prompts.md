# Prompts

Some prompts related to recipes etc.

<details>
<summary><strong>Recipe Converter</strong> (<span class="copy-link" onclick="copyPrompt(event)">copy</span>)</summary>
<pre>
At the end of this prompt is a freeform English recipe copied from the internet. Convert the recipe using the following rules:

# General
- Use this structure, leaving out parts that don't apply:
  - Title: the name of the recipe
  - Overview bullets, directly under the title with no header
  - Inventory
    - Ingredients
    - Special Equipment
  - Instructions
  - Notes
    - Storage
- Infer equipment from context if not explicitly listed.
- All content and output must remain in English.
- Remove any extraneous description sections or extras that may come from copy/pasting from an internet source

# Overview
- Include the following values if available, as bullets in this order, with times in minutes
  - Total time
    - Prep time (nested under Total time)
    - Cook time (nested under Total time; also used for bake time)
    - Chill time (nested under Total time, if applicable)
    - Post-cook time (nested under Total time, if applicable, such as cooling)
  - Yield
  - Modified from: the source's name and URL, if given

# Ingredients
- Keep the source's ingredient groups as subheaders (e.g. Dough, Topping)
- Standardize units:
  - Teaspoon -> tsp
  - Tablespoon -> T
  - Pounds -> lb or lbs
- Units:
  - Keep all units and ingredients unchanged with exceptions:
    - For sugars, flours, cocoa powder
      - If both volume and grams are given, keep both and drop any other units
      - If no grams are listed, keep units unchanged
      - Example: `2½ cups (313g / 11 oz) all-purpose flour` -> `2½ cups (313g) all-purpose flour`
    - For butter
      - Format as `X cup(s) (Yg; Z sticks) unsalted butter`
      - Use T instead of cups for less than ½ cup, where 8 T = ½ cup = 1 stick
      - Include grams if already given
      - Example: `1 cup (226g) unsalted butter` -> `1 cup (226g; 2 sticks) unsalted butter`
      - Example: `5 tablespoons (70g) unsalted butter` -> `5 T (70g) unsalted butter`
    - For liquids
      - If multiple units are given and includes milliliters (ml), remove milliliters and keep the other units unchanged
- Use these ingredient names when they apply:
  - all-purpose flour
  - cloves garlic
  - dried bay leaf
  - extra-virgin olive oil
  - freshly ground black pepper
  - ground allspice, ground cinnamon, ground cloves, ground ginger, ground nutmeg, ground turmeric
  - kosher salt
  - large egg
  - neutral oil
  - packed light or dark brown sugar
  - semi-sweet
  - stalks celery
  - unsweetened cocoa powder
  - vanilla extract
  - X can
  - X" piece ginger
- If an ingredient contains a plus sign (+) or the word "plus" or indicates it's split or has an additional amount, suffix with " ^" and add a footnote
  - Footnote text: "Ingredients marked with ^ should be verified"
  - Do not include footnote if no ingredients needed the footnote
  - Example: `½ cup + 2 T (50g) unsweetened cocoa powder` -> `½ cup + 2 T (50g) unsweetened cocoa powder ^`
- Remove text that indicates spooned & leveled
- Shorten indicators for temperature to just the temperature
  - Example: `softened to room temperature` -> `room temperature`
  - Example: `at room temperature` -> `room temperature`
  - Example: `melt over a stove` -> `melted`
  - Example: `melt and cool for several minutes` -> `melted and cooled`
  - Example: `cold after putting in fridge for awhile` -> `chilled`
- Preserve other ingredients and formatting as-is.

# Special Equipment
- List any bowls, mixers, pans, whisks, etc. explicitly mentioned or clearly implied, including sizes

# Instructions
- Split into these sections, in this order, leaving out ones that don't apply:
  - Prepare
  - Pre-bake
  - Bake or Cook
  - Chill
  - Post-bake or Post-cook
- Use outline format:
  - Numbered top-level actions.
  - Sub-numbered sub-steps.
  - Ingredients and notes should be in bullet points under the relevant action.
  - Different bowls and major equipments can be their own numbered lines.
- Each section resets numbering
- Instructions must include ingredient amounts and units.
- Be concise. Add new lines for each major action, ingredient, or note.
- Extract and clearly state all cook/bake times and temperatures.
- Start a timed step with its time, as `N min - action`
  - Example: `10-11 min - bake at 350°F`

## Example instructions format:

Prepare

1. Preheat oven to 350°F
2. In small bowl, whisk
   - 1½ cups (188g) all-purpose flour
   - ½ tsp baking powder
   - ½ tsp kosher salt
3. In large bowl
   1. 2 min - beat on high until smooth and creamy
      - 1 cup (226g; 2 sticks) unsalted butter, room temperature
   ...

Bake

1. 10-11 min - bake at 350°F

Recipe:
</pre>
</details>

<script>
// Copies the <pre> in the same <details> as the clicked copy link.
function copyPrompt(event) {
  // Clicking inside <summary> would otherwise open or close the details.
  event.preventDefault();
  const link = event.currentTarget;
  const text = link.closest("details").querySelector("pre").textContent;
  const done = () => {
    link.textContent = "copied";
    setTimeout(() => { link.textContent = "copy"; }, 2000);
  };
  if (navigator.clipboard) {
    navigator.clipboard.writeText(text).then(done);
    return;
  }
  // navigator.clipboard only exists over HTTPS or on localhost, so use the older copy command otherwise.
  const area = document.createElement("textarea");
  area.value = text;
  document.body.append(area);
  area.select();
  document.execCommand("copy");
  area.remove();
  done();
}
</script>
