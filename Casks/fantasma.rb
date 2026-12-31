cask "fantasma" do
  version "0.9.0"
  sha256 "06485f7326cd096ca2a6e74ad5762dab9485b55885751255b496547870021768"

  url "https://github.com/andrew-bierman/fantasma/releases/download/v#{version}/Fantasma-#{version}-arm64.zip"
  name "Fantasma"
  desc "Ghostty-powered quick-launch terminal overlay for macOS"
  homepage "https://github.com/andrew-bierman/fantasma"

  app "Fantasma-#{version}/Fantasma.app"
  binary "#{appdir}/Fantasma.app/Contents/MacOS/Fantasma", target: "fantasma"

  caveats "Apple silicon only."
end
