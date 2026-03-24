# Chat Room

terminal-based chat room with python sockets. runs on your local network (or localhost for testing)

## how to use

### start the server
```
python server.py
```

### connect as a client (in a new terminal)
```
python client.py
```

it'll ask for your username then you can start chatting

## commands
- `/msg <username> <message>` - send a private message
- `/list` - see who's online
- `/help` - show commands
- `/quit` - disconnect

## server commands (from server terminal)
- `kick <username>` - kick a user
- `announce <message>` - send a server announcement

## running with friends
change the HOST in client.py to the server's ip address. make sure port 5555 is open

## known issues
- sometimes you get a weird error when someone disconnects but it still works
- no message history (messages are gone if you disconnect)
- no encryption so dont send anything sensitive lol

made this for fun after learning about sockets in cs. its not production ready obviously but its cool for messing around on a local network

## demo
```
[Server] vijith has joined the chat
[Server] marcus has joined the chat
vijith: yo
marcus: whats good
vijith: /msg marcus check discord
[PM from vijith]: check discord
```
