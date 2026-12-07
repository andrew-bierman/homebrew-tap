class Abacus < Formula
  desc "TUI/CLI cockpit for coding agents, tasks, leases, queues and board"
  homepage "https://github.com/andrew-bierman/abacus"
  license "GPL-3.0-or-later"

  on_macos do
    if Hardware::CPU.arm?
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.15.0/abacus_0.15.0_darwin_arm64.tar.gz"
      sha256 "ae4708c51a8104155ce5573c54609d8145702c910c43275ded203be754bb6059"
    else
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.15.0/abacus_0.15.0_darwin_amd64.tar.gz"
      sha256 "bd0a1e93c367c974786732e049f647055796a1efefeb53a3b22dc572049a3458"
    end
  end

  on_linux do
    if Hardware::CPU.arm?
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.15.0/abacus_0.15.0_linux_arm64.tar.gz"
      sha256 "4cdfb5550f9cd6760b776c3c576f1d27ff5fc94c8afdb5113f52b5a085f8533c"
    else
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.15.0/abacus_0.15.0_linux_amd64.tar.gz"
      sha256 "6bf28b41d4728e32a3590205a134db88a69bec316b1bef39767773adc9fe21c6"
    end
  end

  def install
    bin.install "abacus"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/abacus version")
  end
end
