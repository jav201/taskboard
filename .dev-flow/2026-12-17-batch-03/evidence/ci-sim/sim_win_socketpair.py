"""Simulate Windows' socket.socketpair(): no AF_UNIX pair, so the stdlib emulates
one by connecting two AF_INET sockets over loopback (`_fallback_socketpair`) —
what asyncio's event loop calls for its self-pipe."""
import socket
socket.socketpair = socket._fallback_socketpair
