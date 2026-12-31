class Abacus < Formula
  desc "TUI/CLI cockpit for coding agents, tasks, leases, queues and board"
  homepage "https://github.com/andrew-bierman/abacus"
  license "GPL-3.0-or-later"

  on_macos do
    if Hardware::CPU.arm?
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.101.5/abacus_0.101.5_darwin_arm64.tar.gz"
      sha256 "7d33354a0ef4faccbe8c3bf1d74136686ab5b0668632da1666fc71fc0504938e"
    else
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.101.5/abacus_0.101.5_darwin_amd64.tar.gz"
      sha256 "1afa54aa88f74b976d7bd356aed5f550a082af3c4ae19f2ce5981f40409f8934"
    end
  end

  on_linux do
    if Hardware::CPU.arm?
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.101.5/abacus_0.101.5_linux_arm64.tar.gz"
      sha256 "14d67e01dea73be6babe8f47725e06f932688ce28fc93d30212af5d2f1bfaad0"
    else
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.101.5/abacus_0.101.5_linux_amd64.tar.gz"
      sha256 "bc86fefe1bcb0817c18d1f1cd5cef34876fff4e052491d510223531a9df9e581"
    end
  end

  def install
    bin.install "abacus"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/abacus version")
  end
end
