"""Original seed-42, 128×128×3, five-repeat median benchmark."""
import json
import platform
from datetime import datetime, timezone
from pathlib import Path
import statistics
import time
import numpy as np
from .box_blur import box_blur_reference, box_blur, box_blur_fast


def run_benchmark(output):
    image = np.random.default_rng(42).integers(0, 256, (128, 128, 3), dtype=np.uint8)
    cpu = platform.processor() or platform.machine()
    cpuinfo = Path("/proc/cpuinfo")
    if cpuinfo.exists():
        cpu = next((line.split(":", 1)[1].strip() for line in cpuinfo.read_text().splitlines() if line.startswith("model name")), cpu)
    result = {"measured_at_utc": datetime.now(timezone.utc).isoformat(), "shape": list(image.shape), "dtype": str(image.dtype), "seed": 42, "repetitions": 5, "statistic": "median", "unit": "ms", "python": platform.python_version(), "numpy": np.__version__, "platform": platform.platform(), "cpu": cpu, "results": []}
    for k in (3, 7, 15):
        reference = box_blur_reference(image, k)
        for fn in (box_blur_reference, box_blur, box_blur_fast):
            np.testing.assert_array_equal(reference, fn(image, k))
            durations = []
            for _ in range(5):
                t = time.perf_counter()
                fn(image, k)
                durations.append((time.perf_counter() - t) * 1000)
            result["results"].append({"kernel": k, "method": fn.__name__, "median_ms": statistics.median(durations)})
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    (output / "benchmark.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    lines = ["CURRENT measurements (historical results are in benchmark_historical.txt)", *(f"{key}: {value}" for key, value in result.items() if key != "results"), "Numerical equivalence checked before timing each method."]
    lines += [f'{row["kernel"]:2d} {row["method"]:20s} {row["median_ms"]:9.3f} ms' for row in result["results"]]
    text = "\n".join(lines) + "\n"
    (output / "benchmark.txt").write_text(text, encoding="utf-8")
    print(text)
    return result
