#pragma once
#include <cstdint>
#include <vector>
extern "C" {
#include <libavcodec/avcodec.h>
}

// This helper does not open or encode any video/audio codec.
class AribTranscoder
{
public:
  explicit AribTranscoder(const AVCodecParameters* parameters = nullptr);
  ~AribTranscoder();
  AribTranscoder(const AribTranscoder&) = delete;
  AribTranscoder& operator=(const AribTranscoder&) = delete;
  void Flush();
  // Return 1 for a generated DVB subtitle packet, 0 for management/no change,
  // or a negative FFmpeg error. The caller owns and must unref output.
  int Convert(const AVPacket& input, AVRational timeBase, AVPacket& output);
private:
  AVCodecContext* m_decoder = nullptr;
  AVCodecContext* m_encoder = nullptr;
  std::vector<uint8_t> m_buffer;
};
