class Abacus < Formula
  desc "TUI/CLI cockpit for coding agents, tasks, leases, queues and board"
  homepage "https://github.com/andrew-bierman/abacus"
  license "GPL-3.0-or-later"

  on_macos do
    if Hardware::CPU.arm?
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.20.1/abacus_0.20.1_darwin_arm64.tar.gz"
      sha256 "11adbe4d6e8cba1a3841a72acb2b55f0dd09cd8be1a95f30bf9036bf4ade849e"
    else
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.20.1/abacus_0.20.1_darwin_amd64.tar.gz"
      sha256 "e7899298b18b99da61d7b13fb03139195e736fdc83df0cefbcd550108bae1fb4"
    end
  end

  on_linux do
    if Hardware::CPU.arm?
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.20.1/abacus_0.20.1_linux_arm64.tar.gz"
      sha256 "4826cdb8a0ef837abf96011b656e5cf72aab99f525178be9c49523be1ae9ffc1"
    else
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.20.1/abacus_0.20.1_linux_amd64.tar.gz"
      sha256 "79a0504e2f4a693a00286c2be5d2f8caa207e221d34da727cd23788839597875"
    end
  end

  def install
    bin.install "abacus"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/abacus version")
  end
end
