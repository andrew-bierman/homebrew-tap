cask "rex-chat" do
  version "0.11.0"
  sha256 "44bff037b8c9400d07390f5fcfa6159e69f523f6f03711efc64f381d4fd0e39e"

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
