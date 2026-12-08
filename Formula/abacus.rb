class Abacus < Formula
  desc "TUI/CLI cockpit for coding agents, tasks, leases, queues and board"
  homepage "https://github.com/andrew-bierman/abacus"
  license "GPL-3.0-or-later"

  on_macos do
    if Hardware::CPU.arm?
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.20.5/abacus_0.20.5_darwin_arm64.tar.gz"
      sha256 "2d92020e151820db063b5adb5d7c73d7f4128ea8a7623c1a49e46e485fa1f4e1"
    else
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.20.5/abacus_0.20.5_darwin_amd64.tar.gz"
      sha256 "329204c4fd0e0781077049e9dccf72d8ed5eb53d8550dd7d297d3d7f49b2f354"
    end
  end

  on_linux do
    if Hardware::CPU.arm?
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.20.5/abacus_0.20.5_linux_arm64.tar.gz"
      sha256 "e35286c1c6a1bb84bb0b580e1ec2dec392a4c24b81adacf06233836ed34dbab6"
    else
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.20.5/abacus_0.20.5_linux_amd64.tar.gz"
      sha256 "a2ffee40a6ab1e460119b563feb6c69100a17856b01cfd1d7ced3e3191c6f7c3"
    end
  end

  def install
    bin.install "abacus"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/abacus version")
  end
end
