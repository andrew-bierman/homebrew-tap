cask "rex-chat" do
  version "0.10.1"
  sha256 "d69ab9571261938371dfc591152ecf68124ebbdd6e746c115df5aaec999ca376"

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
