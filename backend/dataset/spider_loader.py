import json
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]


# resolved dataset locations
_SPIDER_CANDIDATES = (
    PROJECT_ROOT.parent / "spider_data" / "spider_data",
    PROJECT_ROOT.parent / "spider_data",
    PROJECT_ROOT / "spider_data" / "spider_data",
    PROJECT_ROOT / "spider_data",
)

SPIDER_DIR = next(
    (path for path in _SPIDER_CANDIDATES if (path / "tables.json").is_file()),
    _SPIDER_CANDIDATES[0],
)


class SpiderDatasetLoader:
    def __init__(self):
        self.train_path = SPIDER_DIR / "train_spider.json"
        self.dev_path = SPIDER_DIR / "dev.json"
        self.schema_path = SPIDER_DIR / "tables.json"

    def load_json(self, path):
        if not path.exists():
            raise FileNotFoundError(f"Dataset file not found: {path}")

        with path.open("r", encoding="utf-8") as file:
            return json.load(file)

    def load_train(self):
        return self.load_json(self.train_path)

    def load_dev(self):
        return self.load_json(self.dev_path)

    def load_schemas(self):
        return self.load_json(self.schema_path)

    def summary(self):
        train = self.load_train()
        dev = self.load_dev()
        schemas = self.load_schemas()

        return {
            "train_examples": len(train),
            "dev_examples": len(dev),
            "schemas": len(schemas),
        }


if __name__ == "__main__":
    loader = SpiderDatasetLoader()
    print("Spider dataset:", loader.summary())
