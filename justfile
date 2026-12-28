default:
    @just --list

# Add specific file, commit, and push
push file message:
    git add "{{file}}"
    git commit -m "{{message}}"
    git push
