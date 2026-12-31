import { useQuery } from "@tanstack/react-query";
import QRCode from "qrcode";
import { get } from "../../api/client";
import { Problem } from "../../components/Problem";
import { Waiting } from "../../kit/parts";

interface Setup {
  secret: string;
  address: string;
}

/** Shows the picture that an authenticator app scans, once. */
export function CodeSetup() {
  const setup = useQuery({
    queryKey: ["code-setup"],
    queryFn: async () => {
      const found = await get<Setup>("/api/sign-in/code-setup");
      return { ...found, picture: await QRCode.toDataURL(found.address) };
    },
    // Every call makes a new secret, so nothing may ask for it a second time by itself.
    staleTime: "static",
    gcTime: 0,
    retry: false,
  });
  return (
    <div style={{ display: "grid", gap: 10 }}>
      {setup.isPending && <Waiting />}
      {setup.data && (
        <>
          <img src={setup.data.picture} alt="Code to scan with the authenticator app" style={{ justifySelf: "center" }} />
          <p className="k-quiet" style={{ overflowWrap: "anywhere" }}>
            Or type this key into the app: {setup.data.secret}
          </p>
        </>
      )}
      <Problem error={setup.error} onRetry={() => void setup.refetch()} />
    </div>
  );
}
