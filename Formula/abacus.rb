class Abacus < Formula
  desc "TUI/CLI cockpit for coding agents, tasks, leases, queues and board"
  homepage "https://github.com/andrew-bierman/abacus"
  license "GPL-3.0-or-later"

  on_macos do
    if Hardware::CPU.arm?
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.20.0/abacus_0.20.0_darwin_arm64.tar.gz"
      sha256 "3ab0ff9edf5ee2930e7a3b48eebab52cb4f23304357b33ffbc7b56aef2dabe78"
    else
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.20.0/abacus_0.20.0_darwin_amd64.tar.gz"
      sha256 "a121c8cecf016338431850f92710b318329fd6af5fc95b0bd34c2ec9da50b27f"
    end
  end

  on_linux do
    if Hardware::CPU.arm?
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.20.0/abacus_0.20.0_linux_arm64.tar.gz"
      sha256 "39fbac5fb1c5cb4357f3654115833221ae407ea580b6ee5d4e776adfff870810"
    else
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.20.0/abacus_0.20.0_linux_amd64.tar.gz"
      sha256 "b9d7912d602aa273e0d1f916e35ddadb234ec1c89b5ab9865d3df353c22674a6"
    end
  end

  def install
    bin.install "abacus"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/abacus version")
  end
end
