@echo off
pushd "\\wsl.localhost\Ubuntu\tmp\claude-1000\s\332812244727\scratchpad\blog3"
set PATH=C:\Ruby32-x64\bin;%PATH%
call bundle exec jekyll build --future -s . -d "\\wsl.localhost\Ubuntu\tmp\claude-1000\s\332812244727\scratchpad\site"
popd
