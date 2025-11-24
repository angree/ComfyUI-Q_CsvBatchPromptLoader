from .q_csv_batch_prompt_loader import QCsvBatchPromptLoader

NODE_CLASS_MAPPINGS = {
    "QCsvBatchPromptLoader": QCsvBatchPromptLoader
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "QCsvBatchPromptLoader": "Q CSV Batch Prompt Loader"
}

__all__ = ['NODE_CLASS_MAPPINGS', 'NODE_DISPLAY_NAME_MAPPINGS']