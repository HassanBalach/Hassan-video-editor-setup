# piece 1 time (seconds) -> kept ranges; cuts sit in real silence
RAWSEG=[(.40,5.44),(6.08,14.14),(14.30,23.56),(24.52,25.52),(26.68,28.84),(29.22,31.72),(32.06,40.62),(41.32,44.84),(45.43,46.68),(47.31,51.18),(52.81,54.40)]
SEG=[(s,round((e-s)*30)) for s,e in RAWSEG];TURN=3   # from segment 3 ("But wait") the camera is at the bookshelf
