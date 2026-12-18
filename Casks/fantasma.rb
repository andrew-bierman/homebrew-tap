cask "fantasma" do
  version "0.4.19"
  sha256 "9919ed425d9b5df95baca2c19618fba8aee2a001fddcf91216196c0d8348d5ed"

  url "https://github.com/andrew-bierman/fantasma/releases/download/v#{version}/Fantasma-#{version}-arm64.zip"
  name "Fantasma"
  desc "Ghostty-powered quick-launch terminal overlay for macOS"
  homepage "https://github.com/andrew-bierman/fantasma"

  app "Fantasma-#{version}/Fantasma.app"
  binary "#{appdir}/Fantasma.app/Contents/MacOS/Fantasma", target: "fantasma"

  caveats "Apple silicon only."
end
