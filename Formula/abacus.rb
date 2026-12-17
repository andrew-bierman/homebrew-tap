class Abacus < Formula
  desc "TUI/CLI cockpit for coding agents, tasks, leases, queues and board"
  homepage "https://github.com/andrew-bierman/abacus"
  license "GPL-3.0-or-later"

  on_macos do
    if Hardware::CPU.arm?
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.22.3/abacus_0.22.3_darwin_arm64.tar.gz"
      sha256 "85883a0921bbae54a862727bdc855ec1a5e6cabb76f9033782821ae993baa1ad"
    else
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.22.3/abacus_0.22.3_darwin_amd64.tar.gz"
      sha256 "89bd9c00b168577ea1a55f205bb802e98b27776abf569536bfecff1564e812b1"
    end
  end

  on_linux do
    if Hardware::CPU.arm?
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.22.3/abacus_0.22.3_linux_arm64.tar.gz"
      sha256 "49137d963e4278120e46b36f1919848ae381870a4518c7677534505583c63a23"
    else
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.22.3/abacus_0.22.3_linux_amd64.tar.gz"
      sha256 "2d4020de872d0d08fef4ae2e974ae65ff34a5086a6f7550bd0d3a2f858964eff"
    end
  end

  def install
    bin.install "abacus"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/abacus version")
  end
end
