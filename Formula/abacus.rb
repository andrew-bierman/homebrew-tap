class Abacus < Formula
  desc "TUI/CLI cockpit for coding agents, tasks, leases, queues and board"
  homepage "https://github.com/andrew-bierman/abacus"
  license "GPL-3.0-or-later"

  on_macos do
    if Hardware::CPU.arm?
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.21.1/abacus_0.21.1_darwin_arm64.tar.gz"
      sha256 "69980612aed9c908365c986d7f1fcb6bd5d1f7eab3987e901f8765059e0e35ef"
    else
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.21.1/abacus_0.21.1_darwin_amd64.tar.gz"
      sha256 "7cdeb797f86ebf8519a64734acb8ef7f09e5228b9b018363d596e8264e644558"
    end
  end

  on_linux do
    if Hardware::CPU.arm?
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.21.1/abacus_0.21.1_linux_arm64.tar.gz"
      sha256 "7197472dc7848c6efc9e75044c5889ff3508baaffd6ee0d9a2ffe48eadba8558"
    else
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.21.1/abacus_0.21.1_linux_amd64.tar.gz"
      sha256 "8ed4641a72b374d11acac6747d967c025aae072e78376ea3ca89f2b79338638b"
    end
  end

  def install
    bin.install "abacus"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/abacus version")
  end
end
