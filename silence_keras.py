"""
Monkeypatch Keras to suppress model serialization printing
"""
import sys
import os

# Suppress before any TensorFlow/Keras imports
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'

# Redirect output during imports
class NullWriter:
    def write(self, s):
        pass
    def flush(self):
        pass
    def close(self):
        pass

original_stdout = sys.stdout
original_stderr = sys.stderr

# Redirect to null during TensorFlow import
sys.stdout = NullWriter()
sys.stderr = NullWriter()

try:
    import tensorflow as tf
    tf.get_logger().setLevel('FATAL')
finally:
    sys.stdout = original_stdout
    sys.stderr = original_stderr

# Monkeypatch json.dumps to suppress model architecture
import json
_original_dumps = json.dumps

def patched_dumps(obj, **kwargs):
    """Suppress large model configs from printing"""
    result = _original_dumps(obj, **kwargs)
    # Don't print model architecture JSON
    if len(result) > 10000 and ('keras' in result.lower() or 'resnet' in result.lower()):
        return '{}'
    return result

json.dumps = patched_dumps
