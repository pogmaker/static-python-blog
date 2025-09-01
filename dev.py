from livereload import Server, shell

server = Server()

# Rebuild when content or templates change
server.watch('content/*.md', shell('python build.py'))
server.watch('templates/*.html', shell('python build.py'))
server.watch('static/*', shell('python build.py'))

# Serve the dist/ folder on localhost:8000
server.serve(root='dist', port=8000)