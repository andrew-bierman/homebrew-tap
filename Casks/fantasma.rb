cask "fantasma" do
  version "0.4.32"
  sha256 "c75341b584873982f35fdc7fdfc381b5fc754fed34d0c93625d8b4dfe262efc6"

  url "https://github.com/andrew-bierman/fantasma/releases/download/v#{version}/Fantasma-#{version}-arm64.zip"
  name "Fantasma"
  desc "Ghostty-powered quick-launch terminal overlay for macOS"
  homepage "https://github.com/andrew-bierman/fantasma"

  app "Fantasma-#{version}/Fantasma.app"
  binary "#{appdir}/Fantasma.app/Contents/MacOS/Fantasma", target: "fantasma"

  caveats "Apple silicon only."
end
