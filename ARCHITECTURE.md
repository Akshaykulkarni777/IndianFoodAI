# Architecture

User input (food text + serving grams OR meal photo)
-> Responsive HTML/CSS/JavaScript frontend
-> FastAPI endpoints
-> Optional multimodal AI food recognition / text estimate
-> Food record retrieval from SQL nutrition database
-> Nutrient scaling: per-100-g value x serving grams / 100
-> Nutrition result and meal log

This follows the high-level ideas in the supplied DietAI24 paper: food recognition, portion estimation, retrieval from a nutrition knowledge base, and nutrient calculation. It does not reproduce the paper's proprietary setup, 65-component FNDDS corpus, or reported benchmark accuracy.
