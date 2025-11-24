import csv
import os
import hashlib
import logging
import folder_paths

class QCsvBatchPromptLoader:
    @classmethod
    def INPUT_TYPES(cls):
        # Skanowanie folderu prompts w poszukiwaniu plików CSV
        prompt_files = []
        try:
            # Rejestrujemy folder prompts
            if not hasattr(folder_paths, 'folder_names_and_paths'):
                folder_paths.folder_names_and_paths = {}
            
            if 'q_csv_prompts' not in folder_paths.folder_names_and_paths:
                prompts_dir = os.path.join(os.path.dirname(__file__), 'prompts')
                os.makedirs(prompts_dir, exist_ok=True)
                folder_paths.add_model_folder_path('q_csv_prompts', prompts_dir)
            
            prompts_paths = folder_paths.get_folder_paths('q_csv_prompts')
            for prompts_path in prompts_paths:
                if os.path.exists(prompts_path):
                    for root, dirs, files in os.walk(prompts_path):
                        for file in files:
                            if file.endswith('.csv'):
                                file_path = os.path.join(root, file)
                                rel_path = os.path.relpath(file_path, prompts_path)
                                prompt_files.append(rel_path)
        except Exception as e:
            logging.warning(f"[QCSVBatchPromptLoader] Error scanning prompts folder: {str(e)}")
            prompt_files = []
        
        # Jeśli nie ma plików, dodaj placeholder
        if not prompt_files:
            prompt_files = ["no_csv_files_found.csv"]
        
        return {
            "required": {
                "prompt_file": (sorted(prompt_files),),
                "start_index": ("INT", {
                    "default": 1,
                    "min": 1,
                    "max": 999999,
                    "step": 1,
                    "tooltip": "Numer pierwszego promptu do załadowania"
                }),
                "load_count": ("INT", {
                    "default": 0,
                    "min": 0,
                    "max": 999999,
                    "step": 1,
                    "tooltip": "Ile promptów załadować (0 = wszystkie)"
                }),
                "index_padding": ("INT", {
                    "default": 5,
                    "min": 1,
                    "max": 10,
                    "step": 1,
                    "tooltip": "Ile znaków ma mieć index_string (dodaje zera z przodu)"
                }),
            },
            "optional": {
                "csv_path_override": ("STRING", {
                    "default": "",
                    "multiline": False,
                    "tooltip": "Opcjonalna bezpośrednia ścieżka do pliku CSV (nadpisuje prompt_file)"
                }),
                "reload": ("BOOLEAN", {
                    "default": False,
                    "label_on": "reload if changed",
                    "label_off": "cache",
                    "tooltip": "Czy przeładować plik jeśli się zmienił"
                }),
            }
        }
    
    RETURN_TYPES = ("INT", "STRING", "STRING", "STRING", "STRING")
    RETURN_NAMES = ("index", "filename", "positive_prompt", "negative_prompt", "index_string")
    OUTPUT_IS_LIST = (True, True, True, True, True)
    
    FUNCTION = "load_prompts"
    CATEGORY = "Q CSV Tools"
    
    @staticmethod
    def IS_CHANGED(prompt_file, start_index=1, load_count=0, index_padding=5, csv_path_override="", reload=False):
        """Sprawdza czy plik się zmienił - dla cachingu"""
        logging.info(f"[QCSVBatchPromptLoader DEBUG] IS_CHANGED called with: prompt_file={prompt_file}, start_index={start_index}, load_count={load_count}")
        
        # Określamy która ścieżka jest używana
        if csv_path_override:
            csv_path = csv_path_override
        else:
            # Szukamy pliku w folderze prompts
            matched_path = None
            try:
                for prompts_path in folder_paths.get_folder_paths('q_csv_prompts'):
                    full_path = os.path.join(prompts_path, prompt_file)
                    logging.info(f"[QCSVBatchPromptLoader DEBUG] Checking path: {full_path}")
                    if os.path.exists(full_path):
                        matched_path = full_path
                        logging.info(f"[QCSVBatchPromptLoader DEBUG] Found file at: {matched_path}")
                        break
            except:
                pass
            csv_path = matched_path
        
        if not csv_path or not os.path.exists(csv_path):
            logging.error(f"[QCSVBatchPromptLoader DEBUG] File not found or doesn't exist: {csv_path}")
            return float('NaN')
        
        if not reload:
            # Zwracamy parametry jako klucz cache
            return f"{csv_path}_{start_index}_{load_count}_{index_padding}"
        else:
            # Zwracamy hash pliku dla reload
            md5 = hashlib.md5()
            try:
                with open(csv_path, 'rb') as f:
                    while True:
                        chunk = f.read(8192)
                        if not chunk:
                            break
                        md5.update(chunk)
                return f"{md5.hexdigest()}_{start_index}_{load_count}_{index_padding}"
            except Exception as e:
                logging.error(f"[QCSVBatchPromptLoader] Error reading file for hash: {str(e)}")
                return float('NaN')
    
    @staticmethod
    def load_prompts(prompt_file, start_index=1, load_count=0, index_padding=5, csv_path_override="", reload=False):
        """Główna funkcja ładująca prompty z CSV"""
        
        logging.info(f"[QCSVBatchPromptLoader DEBUG] ========== LOAD_PROMPTS START ==========")
        logging.info(f"[QCSVBatchPromptLoader DEBUG] Parameters: prompt_file={prompt_file}, start_index={start_index}, load_count={load_count}, index_padding={index_padding}")
        
        # Określamy która ścieżka jest używana
        if csv_path_override:
            csv_path = csv_path_override
            logging.info(f"[QCSVBatchPromptLoader DEBUG] Using override path: {csv_path}")
        else:
            # Szukamy pliku w folderze prompts
            matched_path = None
            try:
                for prompts_path in folder_paths.get_folder_paths('q_csv_prompts'):
                    full_path = os.path.join(prompts_path, prompt_file)
                    logging.info(f"[QCSVBatchPromptLoader DEBUG] Checking path: {full_path}")
                    if os.path.exists(full_path):
                        matched_path = full_path
                        logging.info(f"[QCSVBatchPromptLoader DEBUG] File found!")
                        break
            except Exception as e:
                logging.error(f"[QCSVBatchPromptLoader DEBUG] Error getting folder paths: {str(e)}")
            csv_path = matched_path
        
        # Sprawdzenie czy plik istnieje
        if not csv_path:
            logging.error(f"[QCSVBatchPromptLoader DEBUG] CSV path is None! File not found: {prompt_file}")
            return ([], [], [], [], [])
        
        if not os.path.exists(csv_path):
            logging.error(f"[QCSVBatchPromptLoader DEBUG] File does not exist: {csv_path}")
            return ([], [], [], [], [])
        
        logging.info(f"[QCSVBatchPromptLoader DEBUG] Loading file: {csv_path}")
        
        # Listy na dane
        indices = []
        filenames = []
        positive_prompts = []
        negative_prompts = []
        indices_string = []
        
        try:
            with open(csv_path, 'r', encoding='utf-8') as csvfile:
                # Używamy średnika jako separatora
                reader = csv.reader(csvfile, delimiter=';')
                
                all_rows = list(reader)
                logging.info(f"[QCSVBatchPromptLoader DEBUG] Total rows read: {len(all_rows)}")
                
                # Pomijamy nagłówek jeśli istnieje (sprawdzamy czy pierwszy wiersz to liczby)
                start_row = 0
                if all_rows and len(all_rows) > 0:
                    logging.info(f"[QCSVBatchPromptLoader DEBUG] First row: {all_rows[0]}")
                    try:
                        int(all_rows[0][0])
                        logging.info(f"[QCSVBatchPromptLoader DEBUG] First row is data (starts with number)")
                    except (ValueError, IndexError):
                        # Pierwszy wiersz to prawdopodobnie nagłówek
                        start_row = 1
                        logging.info(f"[QCSVBatchPromptLoader DEBUG] First row is header, skipping it")
                
                # Przetwarzanie wierszy
                row_num = 0
                for row in all_rows[start_row:]:
                    row_num += 1
                    logging.info(f"[QCSVBatchPromptLoader DEBUG] Processing row {row_num}: {row}")
                    
                    if len(row) < 1:
                        logging.info(f"[QCSVBatchPromptLoader DEBUG] Row {row_num} is empty, skipping")
                        continue
                    
                    # Parsowanie kolumn (z obsługą pustych pól)
                    try:
                        index = int(row[0]) if len(row) > 0 and row[0].strip() else 0
                        logging.info(f"[QCSVBatchPromptLoader DEBUG] Row {row_num} index: {index}")
                    except Exception as e:
                        logging.error(f"[QCSVBatchPromptLoader DEBUG] Row {row_num} failed to parse index: {e}")
                        continue
                        
                    filename = row[1].strip() if len(row) > 1 else ""
                    positive = row[2].strip() if len(row) > 2 else ""
                    negative = row[3].strip() if len(row) > 3 else ""
                    
                    logging.info(f"[QCSVBatchPromptLoader DEBUG] Row {row_num} parsed: index={index}, filename='{filename}', positive='{positive[:50]}...', negative='{negative[:50]}...'")
                    
                    # Dodajemy tylko jeśli index >= start_index
                    if index >= start_index:
                        indices.append(index)
                        filenames.append(filename)
                        positive_prompts.append(positive)
                        negative_prompts.append(negative)
                        indices_string.append(str(index).zfill(index_padding))
                        
                        logging.info(f"[QCSVBatchPromptLoader DEBUG] Row {row_num} ADDED to output (total now: {len(indices)})")
                        
                        # Sprawdzamy czy osiągnęliśmy limit
                        if load_count > 0 and len(indices) >= load_count:
                            logging.info(f"[QCSVBatchPromptLoader DEBUG] Reached load_count limit ({load_count}), stopping")
                            break
                    else:
                        logging.info(f"[QCSVBatchPromptLoader DEBUG] Row {row_num} SKIPPED (index {index} < start_index {start_index})")
                
                total_loaded = len(indices)
                logging.info(f"[QCSVBatchPromptLoader DEBUG] Total loaded: {total_loaded} prompts")
                
                if total_loaded == 0:
                    logging.warning(f"[QCSVBatchPromptLoader DEBUG] NO PROMPTS LOADED for start_index={start_index}")
        
        except Exception as e:
            logging.error(f"[QCSVBatchPromptLoader DEBUG] Exception during CSV loading: {str(e)}")
            import traceback
            logging.error(f"[QCSVBatchPromptLoader DEBUG] Traceback: {traceback.format_exc()}")
            return ([], [], [], [], [])
        
        logging.info(f"[QCSVBatchPromptLoader DEBUG] Final output lengths:")
        logging.info(f"[QCSVBatchPromptLoader DEBUG]   indices: {len(indices)}")
        logging.info(f"[QCSVBatchPromptLoader DEBUG]   filenames: {len(filenames)}")
        logging.info(f"[QCSVBatchPromptLoader DEBUG]   positive_prompts: {len(positive_prompts)}")
        logging.info(f"[QCSVBatchPromptLoader DEBUG]   negative_prompts: {len(negative_prompts)}")
        logging.info(f"[QCSVBatchPromptLoader DEBUG]   indices_string: {len(indices_string)}")
        logging.info(f"[QCSVBatchPromptLoader DEBUG] First 3 values of each output:")
        logging.info(f"[QCSVBatchPromptLoader DEBUG]   indices: {indices[:3]}")
        logging.info(f"[QCSVBatchPromptLoader DEBUG]   filenames: {filenames[:3]}")
        logging.info(f"[QCSVBatchPromptLoader DEBUG]   positive_prompts: {[p[:30] for p in positive_prompts[:3]]}")
        logging.info(f"[QCSVBatchPromptLoader DEBUG]   negative_prompts: {[n[:30] for n in negative_prompts[:3]]}")
        logging.info(f"[QCSVBatchPromptLoader DEBUG]   indices_string: {indices_string[:3]}")
        logging.info(f"[QCSVBatchPromptLoader DEBUG] ========== LOAD_PROMPTS END ==========")
        
        return (indices, filenames, positive_prompts, negative_prompts, indices_string)