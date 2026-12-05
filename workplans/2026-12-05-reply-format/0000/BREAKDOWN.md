# Breakdown

1. Move FILE_HEADER, the block writer, parse_files, parse_patch and
   read_reply into reply.py.
2. Callers import reply.
3. The round-trip tests; the whole suite passes unchanged.
