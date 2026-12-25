#include "whisper.h"
#include <algorithm>
#include <string>
#include <vector>

static whisper_context *model;
static whisper_vad_context *vad;
// The server serializes switches and transcription. Keep the current
// context usable if the replacement cannot be initialized.
extern "C" bool load_model(const char *path) {
    auto params = whisper_context_default_params();
    auto next = whisper_init_from_file_with_params(path, params);
    if (!next) return false;
    if (model) whisper_free(model);
    model = next;
    return true;
}

extern "C" bool setup() {
    auto v = whisper_vad_default_context_params();
    v.use_gpu = false;
    vad = whisper_vad_init_from_file_with_params("silero.bin", v);
    return vad != nullptr;
}

// Called serially. Return the last detected speech position in samples.
extern "C" int detect(const float *pcm, int n) {
    if (!whisper_vad_detect_speech(vad, pcm, n)) return -1;
    auto probs = whisper_vad_probs(vad);
    int last = 0, count = 0;
    for (int i=0; i<whisper_vad_n_probs(vad); ++i) {
        if (probs[i] > 0.45f) {
            last = (i+1)*512;
            ++count;
        }
    }
    return count >= 3 ? std::min(n,last) : 0;
}

extern "C" const char *caption(const float *pcm, int n) {
    static std::string text;
    text.clear();
    std::vector<float> audio(pcm,pcm+n);
    audio.resize(std::max(17600,n+3200),0);
    auto p = whisper_full_default_params(WHISPER_SAMPLING_GREEDY);
    p.language = "sv";
    p.n_threads = 4;
    p.no_context = p.no_timestamps = p.single_segment = true;
    p.print_progress = p.print_realtime = p.print_timestamps = false;
    p.temperature_inc = 0;
    p.greedy.best_of = 1;
    if (whisper_full(model,p,audio.data(),audio.size())) return nullptr;
    for (int i=0; i<whisper_full_n_segments(model); ++i)
        text += whisper_full_get_segment_text(model,i);
    return text.c_str();
}
