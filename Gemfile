source "https://rubygems.org"

# GitHub Pages와 동일한 환경으로 로컬 빌드합니다.
gem "github-pages", group: :jekyll_plugins
gem "webrick"

# Ruby 3.4+ 에서 기본 gem에서 빠진 라이브러리
gem "csv"
gem "base64"
gem "bigdecimal"
gem "logger"

group :jekyll_plugins do
  gem "jekyll-feed"
  gem "jekyll-sitemap"
  gem "jekyll-seo-tag"
  gem "jekyll-redirect-from"
end

gem "tzinfo-data", platforms: [:mingw, :mswin, :x64_mingw, :jruby]
gem "wdm", "~> 0.1.0" if Gem.win_platform?
