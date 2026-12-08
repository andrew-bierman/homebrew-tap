class Abacus < Formula
  desc "TUI/CLI cockpit for coding agents, tasks, leases, queues and board"
  homepage "https://github.com/andrew-bierman/abacus"
  license "GPL-3.0-or-later"

  on_macos do
    if Hardware::CPU.arm?
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.20.3/abacus_0.20.3_darwin_arm64.tar.gz"
      sha256 "8b220a67269f9daffdfeb155514aa382bcfdbfc4e416f30dde51b4c099d3b81e"
    else
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.20.3/abacus_0.20.3_darwin_amd64.tar.gz"
      sha256 "36dd5776c188c7a93f616e0a08f8da5d0d1cfa00081ebddf693dc8104d2392c6"
    end
  end

  on_linux do
    if Hardware::CPU.arm?
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.20.3/abacus_0.20.3_linux_arm64.tar.gz"
      sha256 "bfa80e35d793614a19e5fbeac175010857861e45f1551cfaddf06fec78823f97"
    else
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.20.3/abacus_0.20.3_linux_amd64.tar.gz"
      sha256 "29e9d8b4d905e96d77696bfc3038b6331b52827a5275a8f11a6d69e0a91e21b4"
    end
  end

  def install
    bin.install "abacus"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/abacus version")
  end
end
