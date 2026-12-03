# Read a complete FrameNote 2.0 frame

Status: published

## Read the frame

For developers reading a complete FrameNote 2.0 message, first read its two-byte length field. Then read that many payload bytes and return a complete frame. This recipe assumes the full frame is already in memory.
