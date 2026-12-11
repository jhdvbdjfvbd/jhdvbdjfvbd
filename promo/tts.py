"""Kazakh voice-over with Meta MMS-TTS (facebook/mms-tts-kaz), run locally."""
import sys
import numpy as np
import torch
from scipy.io import wavfile
from transformers import VitsModel, AutoTokenizer

LINES = {
    "vo1": "Екі мың теңгеге ғарышқа саяхаттауға дайынсыз ба?",
    "vo2": "Космо тоғыз Ди-де әр дүйсенбі мен сейсенбі күндері барлық билеттер небәрі екі мың теңге!",
    "vo3": "Отбасыңызбен, достарыңызбен бірге қызықты уақыт өткізіп, жаңа эмоциялар мен ұмытылмас әсерлерге бөленіңіз!",
}

out_dir = sys.argv[1]
tok = AutoTokenizer.from_pretrained("facebook/mms-tts-kaz")
model = VitsModel.from_pretrained("facebook/mms-tts-kaz")
model.config.speaking_rate = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0
model.config.noise_scale = 0.6
for key, text in LINES.items():
    inp = tok(text.lower(), return_tensors="pt")
    torch.manual_seed(1)
    with torch.no_grad():
        wav = model(**inp).waveform[0].numpy()
    wav = wav / (np.abs(wav).max() + 1e-9) * 0.95
    wavfile.write(f"{out_dir}/{key}.wav", model.config.sampling_rate, (wav * 32767).astype(np.int16))
    print(key, len(wav) / model.config.sampling_rate, "s")
