import json
import sys
import time
from recognize import decode, model_at, recognize

if __name__ == "__main__":
    model, mime, hint = sys.argv[1:]
    try:
        start = time.perf_counter()
        samples = decode(sys.stdin.buffer.read(8_000_001), mime)
        prep = time.perf_counter() - start
        start = time.perf_counter()
        engine = model_at(model)
        load = time.perf_counter() - start
        result = recognize(engine, samples, None if hint == "auto" else hint)
        print(json.dumps(dict(preprocess_s=prep, load_s=load, **result)))
    except ValueError as exc:
        print(json.dumps({"error": str(exc)}))
