class Abacus < Formula
  desc "TUI/CLI cockpit for coding agents, tasks, leases, queues and board"
  homepage "https://github.com/andrew-bierman/abacus"
  license "GPL-3.0-or-later"

  on_macos do
    if Hardware::CPU.arm?
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.101.6/abacus_0.101.6_darwin_arm64.tar.gz"
      sha256 "1d2c285a5bb628b2ded7e52404b43a68dab0c65b9b36e2f6c48c9f029b3fcf2d"
    else
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.101.6/abacus_0.101.6_darwin_amd64.tar.gz"
      sha256 "d63de409b4bb510c3b83443a99bcd555ca086e277e1099841e39d1c0dd57ff66"
    end
  end

  on_linux do
    if Hardware::CPU.arm?
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.101.6/abacus_0.101.6_linux_arm64.tar.gz"
      sha256 "b0ee70ce7245eba68a538716cc267a233013d0d8178b51b347bfc92907ce6be4"
    else
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.101.6/abacus_0.101.6_linux_amd64.tar.gz"
      sha256 "01e2fe57095f1ed06ecbef901eba67d5b67da27f9e53769df8f29c5392afeeb2"
    end
  end

  def install
    bin.install "abacus"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/abacus version")
  end
end
