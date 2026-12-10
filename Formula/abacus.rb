class Abacus < Formula
  desc "TUI/CLI cockpit for coding agents, tasks, leases, queues and board"
  homepage "https://github.com/andrew-bierman/abacus"
  license "GPL-3.0-or-later"

  on_macos do
    if Hardware::CPU.arm?
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.21.4/abacus_0.21.4_darwin_arm64.tar.gz"
      sha256 "2cc981ab281afdb165c3e0d64bb615cfa0c3f869b58976679a19c52caf7adf9c"
    else
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.21.4/abacus_0.21.4_darwin_amd64.tar.gz"
      sha256 "ab4347c86b5b8b40ea7f363e5d120b960827245d552a71d1e7f2ef332443cd8f"
    end
  end

  on_linux do
    if Hardware::CPU.arm?
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.21.4/abacus_0.21.4_linux_arm64.tar.gz"
      sha256 "7303a6ed0715cc43bbd59ac4cd4b5fc6a3c87761ed42fe5e5b953e9cf433df7a"
    else
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.21.4/abacus_0.21.4_linux_amd64.tar.gz"
      sha256 "1f6964bfa4f3e11a1590700ac30d4fc77b059850e236f7eebcc5465c8d47b426"
    end
  end

  def install
    bin.install "abacus"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/abacus version")
  end
end
