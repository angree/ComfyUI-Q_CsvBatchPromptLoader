# ComfyUI Q CSV Batch Prompt Loader

A ComfyUI custom node for batch generating AI images from CSV files. Instead of manually typing prompts one by one, organize them in a spreadsheet-style CSV file and let the node automatically read and feed them to your workflow. Perfect for generating dozens or hundreds of image variations efficiently.

The node reads a simple CSV file (editable in Notepad, Excel, or any text editor) containing your prompts and filenames, then outputs them as lists that connect directly to your ComfyUI workflow for batch processing.

## TL;DR - Quick Start

**How to use:**
1. Create a CSV file in Notepad or any text editor
2. Write your prompts in this format (use semicolon as separator):
```
1;output_filename_1;your positive prompt here;negative prompt (optional)
2;output_filename_2;another positive prompt;negative prompt (optional)
3;output_filename_3;third prompt;
```
3. Save the file as `my_prompts.csv` in the `prompts/` folder inside this node's directory
4. In ComfyUI, add the "Q CSV Batch Prompt Loader" node to your workflow
5. Select your CSV file from the dropdown
6. Connect the `positive_prompt` and `negative_prompt` outputs to your workflow
7. Run the workflow - it will process all prompts from the CSV file in batch

**That's it!** The node will automatically load all your prompts and process them one by one (or in batches, depending on your workflow setup).

## Features

- **CSV-based Prompt Management**: Store and organize prompts in easy-to-edit CSV files
- **Batch Loading**: Load specific ranges of prompts with start index and count controls
- **File Discovery**: Automatically scans and lists available CSV files in the prompts directory
- **Flexible Output**: Outputs parallel lists of indices, filenames, positive prompts, negative prompts, and padded index strings
- **Caching Support**: Smart caching with optional file change detection
- **Path Override**: Support for direct file path specification in addition to dropdown selection

## Installation

1. Navigate to your ComfyUI custom nodes directory:
   ```bash
   cd ComfyUI/custom_nodes/
   ```

2. Clone this repository:
   ```bash
   git clone https://github.com/angree/ComfyUI-Q_CsvBatchPromptLoader.git
   ```

3. Restart ComfyUI

## CSV File Format

The node expects CSV files with **semicolon (;) as the delimiter** and the following 4 columns:

| Column | Type | Description |
|--------|------|-------------|
| index | integer | Numeric identifier for the prompt (used for ordering and filtering) |
| filename | string | Suggested filename for generated images |
| positive_prompt | string | The positive prompt text |
| negative_prompt | string | The negative prompt text (can be empty) |

### CSV Format with or without Headers

**The CSV file can have a header row or start directly with data.** The node automatically detects if the first row is a header (by checking if the first column starts with a number). Both formats are supported:

**With header:**
```csv
index;filename;positive_prompt;negative_prompt
1;image_001;example positive prompt text here;negative prompt (optional)
2;image_002;another example prompt;low quality, blurry
3;image_003;third example prompt text;
```

**Without header (direct data):**
```csv
1;image_001;example positive prompt text here;negative prompt (optional)
2;image_002;another example prompt;low quality, blurry
3;image_003;third example prompt text;
```

Both formats work identically. If your first row starts with a number, it will be treated as data. If it starts with text, it will be skipped as a header.

## Generating CSV Files with AI

You can use AI tools like ChatGPT, Claude, or other LLMs to generate prompt CSV files. Here are example prompts you can use:

### Example AI Prompt 1: Generate Themed Prompts

```
Generate a CSV file with 20 image prompts for sci-fi spaceships. Use semicolon (;) as delimiter with 4 columns:
1. index (sequential numbers starting from 1)
2. filename (descriptive snake_case name)
3. positive_prompt (detailed description of the spaceship)
4. negative_prompt (leave empty or add quality exclusions)

Theme: Various spaceship types (fighters, cargo ships, cruisers) with different color schemes.
Format each positive prompt to be detailed and specific.
```

### Example AI Prompt 2: Generate Character Variations

```
Create a CSV file with 30 character portrait prompts using semicolon delimiter.
Columns: index;filename;positive_prompt;negative_prompt

Requirements:
- Index: 1-30
- Filename: character_[descriptive_name]
- Positive prompt: "portrait of [character description], [art style], [lighting], [mood]"
- Negative prompt: "blurry, low quality, distorted"

Generate diverse characters with different ethnicities, ages, and styles.
```

### Example AI Prompt 3: Generate Product Variations

```
Generate 50 product photography prompts in CSV format.
Delimiter: semicolon (;)
Columns: index;filename;positive_prompt;negative_prompt

Product: Futuristic smartwatch
Variations: Different angles (front, side, wrist), colors, environments, lighting setups
Filename format: watch_[angle]_[color]_[number]
Include a header row.
```

### Example AI Prompt 4: Style Variations Template

```
Create a CSV with 25 prompts for the same subject in different art styles.
Format: index;filename;positive_prompt;negative_prompt
Delimiter: semicolon

Subject: "a cat sitting on a windowsill"
Styles to include: photorealistic, oil painting, watercolor, anime, pixel art, sketch, 3D render, etc.
Filename: cat_windowsill_[style_name]
```

### Tips for AI-Generated CSV Files

- Always specify **semicolon (;) as the delimiter**
- Request sequential numbering for the index column
- Ask for descriptive, unique filenames in snake_case
- Request detailed positive prompts (the more specific, the better results)
- Negative prompts can be empty or include quality/style exclusions
- Specify whether you want a header row or not
- You can ask the AI to format it as a code block for easy copy-paste

## Usage

1. **Place your CSV files** in the `prompts/` directory within the node folder

2. **Add the node** to your workflow:
   - Find "Q CSV Batch Prompt Loader" in the node menu under "Q CSV Tools"

3. **Configure parameters**:
   - **prompt_file**: Select CSV file from dropdown (auto-populated from prompts folder)
   - **start_index**: First prompt index to load (e.g., start at prompt #5)
   - **load_count**: Number of prompts to load (0 = load all remaining)
   - **index_padding**: Number of digits for padded index string (e.g., 5 → "00001")
   - **csv_path_override** (optional): Direct file path to override dropdown selection
   - **reload**: Enable file change detection for automatic reloading

4. **Connect outputs**:
   - **index**: Original numeric index from CSV
   - **filename**: Suggested filename for saving images
   - **positive_prompt**: Connect to positive prompt inputs
   - **negative_prompt**: Connect to negative prompt inputs
   - **index_string**: Zero-padded index (useful for filename generation)

## Output Format

All outputs are **lists of equal length**, allowing batch processing:

```python
# Example output for 3 loaded prompts:
index = [1, 2, 3]
filename = ["fighter_neon_pink_cyan", "fighter_military_olive_black", "fighter_gold_white_chrome"]
positive_prompt = ["prompt text 1...", "prompt text 2...", "prompt text 3..."]
negative_prompt = ["", "", ""]
index_string = ["00001", "00002", "00003"]  # with padding=5
```

## Use Cases

### Sequential Batch Processing

Load all prompts sequentially:
```
start_index: 1
load_count: 0  (load all)
```

### Chunked Batches

Process prompts in chunks of 10:
```
Batch 1: start_index=1, load_count=10
Batch 2: start_index=11, load_count=10
Batch 3: start_index=21, load_count=10
```

### Resume from Specific Point

Continue from where you left off:
```
start_index: 50
load_count: 0  (load remaining)
```

## Caching Behavior

- **Cache mode** (reload=False): Node caches based on file path and parameters
- **Reload mode** (reload=True): Checks file MD5 hash to detect changes and reload automatically

## Example Workflow

1. Create CSV file with your prompts in `prompts/my_prompts.csv`
2. Add Q CSV Batch Prompt Loader node
3. Select `my_prompts.csv` from dropdown
4. Set `start_index=1`, `load_count=10` to process first 10 prompts
5. Connect `positive_prompt` output to your prompt input
6. Connect `filename` output to filename generation nodes
7. Run batch generation

## Troubleshooting

### No CSV files showing in dropdown

- Ensure CSV files are in the `prompts/` directory
- Check that files have `.csv` extension
- Restart ComfyUI to refresh file list

### Empty outputs

- Verify CSV file uses semicolon (;) as delimiter
- Check that `start_index` is not beyond the range of available prompts
- Review ComfyUI console for debug logs (prefixed with `[QCSVBatchPromptLoader DEBUG]`)

### File not found errors

- Use absolute paths if using `csv_path_override`
- Ensure file permissions allow reading
- Check for typos in filename

## License

MIT License

## Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.
