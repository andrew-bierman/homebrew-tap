class Abacus < Formula
  desc "TUI/CLI cockpit for coding agents, tasks, leases, queues and board"
  homepage "https://github.com/andrew-bierman/abacus"
  license "GPL-3.0-or-later"

  on_macos do
    if Hardware::CPU.arm?
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.13.0/abacus_0.13.0_darwin_arm64.tar.gz"
      sha256 "554b975e29aca4c4d36ce7fe4eef8046b5db8679b05350a3f9cd170f2f1b8bd3"
    else
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.13.0/abacus_0.13.0_darwin_amd64.tar.gz"
      sha256 "a412a300eba13e9b3e87647d912726fbd5863f014ee57d810531a97cb3d6e9b0"
    end
  end

  on_linux do
    if Hardware::CPU.arm?
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.13.0/abacus_0.13.0_linux_arm64.tar.gz"
      sha256 "6a5b3e5fb6273842bcaeef749ddcd803beb0387bccbf2fe2b523258719b4ebf0"
    else
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.13.0/abacus_0.13.0_linux_amd64.tar.gz"
      sha256 "d2d5e5d88a39908836cece32f08476ebe9437a9a2cb804f436c58fb5619a8f78"
    end
  end

  def install
    bin.install "abacus"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/abacus version")
  end
end
