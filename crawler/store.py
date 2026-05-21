import hashlib
import json
from datetime import datetime
from pathlib import Path


class Store:
    def __init__(self, data_dir: Path):
        self.raw_dir = data_dir / "raw"
        self.raw_pdf_dir = data_dir / "raw_pdf"
        self.raw_hwp_dir = data_dir / "raw_hwp"
        self.parsed_dir = data_dir / "parsed"

        for d in [self.raw_dir, self.raw_pdf_dir, self.raw_hwp_dir, self.parsed_dir]:
            d.mkdir(parents=True, exist_ok=True)

        self._seen: set[str] = set()
        self._load_seen()

    def _load_seen(self):
        # raw 디렉토리의 .json 메타 파일에서 hash 로드
        for meta in self.raw_dir.glob("*.json"):
            self._seen.add(meta.stem)
        for meta in self.raw_pdf_dir.glob("*.json"):
            self._seen.add(meta.stem)
        for meta in self.raw_hwp_dir.glob("*.json"):
            self._seen.add(meta.stem)
        # parsed JSONL에서도 로드 (parse 완료 기록)
        for kind in ("pages", "boards", "pdfs"):
            path = self.parsed_dir / f"{kind}.jsonl"
            if path.exists():
                with open(path, encoding="utf-8") as f:
                    for line in f:
                        try:
                            rec = json.loads(line)
                            if "url_hash" in rec:
                                self._seen.add(rec["url_hash"])
                        except json.JSONDecodeError:
                            pass

    @staticmethod
    def url_hash(url: str) -> str:
        return hashlib.sha256(url.encode()).hexdigest()[:16]

    def is_seen(self, url: str) -> bool:
        return self.url_hash(url) in self._seen

    def mark_seen(self, url: str):
        self._seen.add(self.url_hash(url))

    def _write_meta(self, directory: Path, url: str, content_type: str):
        """각 raw 파일 옆에 {hash}.json 메타 파일 저장."""
        h = self.url_hash(url)
        meta = {
            "url_hash": h,
            "url": url,
            "content_type": content_type,
            "saved_at": datetime.now().isoformat(timespec="seconds"),
        }
        (directory / f"{h}.json").write_text(
            json.dumps(meta, ensure_ascii=False), encoding="utf-8"
        )

    def load_url_map(self) -> dict[str, str]:
        """모든 raw 디렉토리의 메타 파일에서 hash → url 매핑 반환."""
        mapping = {}
        for directory in (self.raw_dir, self.raw_pdf_dir, self.raw_hwp_dir):
            for meta_file in directory.glob("*.json"):
                try:
                    rec = json.loads(meta_file.read_text(encoding="utf-8"))
                    mapping[rec["url_hash"]] = rec["url"]
                except (json.JSONDecodeError, KeyError):
                    pass
        # parsed JSONL로도 보완
        for kind in ("pages", "boards", "pdfs"):
            path = self.parsed_dir / f"{kind}.jsonl"
            if path.exists():
                with open(path, encoding="utf-8") as f:
                    for line in f:
                        try:
                            rec = json.loads(line)
                            h = rec.get("url_hash", "")
                            url = rec.get("url") or rec.get("source", "")
                            if h and url and h not in mapping:
                                mapping[h] = url
                        except json.JSONDecodeError:
                            pass
        return mapping

    def save_raw_html(self, url: str, html: str) -> Path:
        h = self.url_hash(url)
        path = self.raw_dir / f"{h}.html"
        path.write_text(html, encoding="utf-8")
        self._write_meta(self.raw_dir, url, "html")
        self._seen.add(h)
        return path

    def save_raw_pdf(self, url: str, content: bytes) -> Path:
        h = self.url_hash(url)
        path = self.raw_pdf_dir / f"{h}.pdf"
        path.write_bytes(content)
        self._write_meta(self.raw_pdf_dir, url, "pdf")
        self._seen.add(h)
        return path

    def save_raw_hwp(self, url: str, content: bytes) -> Path:
        h = self.url_hash(url)
        path = self.raw_hwp_dir / f"{h}.hwp"
        path.write_bytes(content)
        self._write_meta(self.raw_hwp_dir, url, "hwp")
        self._seen.add(h)
        return path

    def append_parsed(self, record: dict, kind: str):
        """kind: 'pages' | 'boards' | 'pdfs'"""
        url = record.get("url") or record.get("source", "")
        h = self.url_hash(url)
        record["url_hash"] = h
        record.setdefault("fetched_at", datetime.now().isoformat(timespec="seconds"))

        path = self.parsed_dir / f"{kind}.jsonl"
        with open(path, "a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")

        self._seen.add(h)

    def stats(self) -> dict:
        raw_html = list(self.raw_dir.glob("*.html"))
        raw_pdf = list(self.raw_pdf_dir.glob("*.pdf"))
        raw_hwp = list(self.raw_hwp_dir.glob("*.hwp"))

        parsed = {}
        for kind in ("pages", "boards", "pdfs"):
            path = self.parsed_dir / f"{kind}.jsonl"
            parsed[kind] = sum(1 for _ in open(path, encoding="utf-8")) if path.exists() else 0

        return {
            "raw_html": {"count": len(raw_html), "size_mb": sum(f.stat().st_size for f in raw_html) / 1e6},
            "raw_pdf": {"count": len(raw_pdf), "size_mb": sum(f.stat().st_size for f in raw_pdf) / 1e6},
            "raw_hwp": {"count": len(raw_hwp), "size_mb": sum(f.stat().st_size for f in raw_hwp) / 1e6},
            "parsed": parsed,
        }
