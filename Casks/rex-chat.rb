cask "rex-chat" do
  version "0.5.0"
  sha256 "480b5810237cca1a76db53e0afca6b0a4c2c26baab14b910748d89f3530e6241"

  url "https://github.com/andrew-bierman/rex-chat/releases/download/v#{version}/Rat.zip"
  name "Rat"
  desc "Chat with coding agents running in Rex"
  homepage "https://github.com/andrew-bierman/rex-chat"

  livecheck do
    url :url
    strategy :github_latest
  end

  depends_on macos: :sonoma
  depends_on arch: :arm64

  app "Rat.app"

  caveats "Apple silicon only. Requires Rex and an ACP coding agent on PATH."
end
