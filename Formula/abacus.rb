class Abacus < Formula
  desc "TUI/CLI cockpit for coding agents, tasks, leases, queues and board"
  homepage "https://github.com/andrew-bierman/abacus"
  license "GPL-3.0-or-later"

  on_macos do
    if Hardware::CPU.arm?
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.22.0/abacus_0.22.0_darwin_arm64.tar.gz"
      sha256 "abb95673815402e28ceca092d6695be29f808c7bd553fef1e84201d3c003ce1e"
    else
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.22.0/abacus_0.22.0_darwin_amd64.tar.gz"
      sha256 "7179fecb46bb65c8cd0b7f00a0abc981faabcf135de10898cd3e289f8422d7b1"
    end
  end

  on_linux do
    if Hardware::CPU.arm?
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.22.0/abacus_0.22.0_linux_arm64.tar.gz"
      sha256 "885967c5d4e452690597cffc452861ca184e3a24f93cf4f996f25f7f42fdc7dc"
    else
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.22.0/abacus_0.22.0_linux_amd64.tar.gz"
      sha256 "e8c0e467cf3696f68a4dd297257d88046362c784ea96dbc6b16f38cf1bc00ae2"
    end
  end

  def install
    bin.install "abacus"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/abacus version")
  end
end
