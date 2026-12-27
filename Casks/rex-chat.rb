cask "rex-chat" do
  version "0.5.2"
  sha256 "6966756e24d0c1da6c8f8c98d3617b0198bfcabe87812f03d13c8b427ce3bb91"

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
