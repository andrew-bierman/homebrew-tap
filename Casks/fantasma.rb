cask "fantasma" do
  version "0.4.14"
  sha256 "0a2eae663281bf77a1ff844ddde9bb39a7a586840d9d649c368920ccfa13fefa"

  url "https://github.com/andrew-bierman/fantasma/releases/download/v#{version}/Fantasma-#{version}-arm64.zip"
  name "Fantasma"
  desc "Ghostty-powered quick-launch terminal overlay for macOS"
  homepage "https://github.com/andrew-bierman/fantasma"

  app "Fantasma-#{version}/Fantasma.app"
  binary "#{appdir}/Fantasma.app/Contents/MacOS/Fantasma", target: "fantasma"

  caveats "Apple silicon only."
end
