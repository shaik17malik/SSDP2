import { useSearchParams } from "react-router-dom";
import { Download, FileText } from "lucide-react";
import PageBreadcrumb from "../../components/PageBreadcrumb";
import { Button, Card } from "../../components/ui";

export default function FileViewerPage() {
  const [params] = useSearchParams();
  const fileUrl = params.get("url") || "";
  const fileName = params.get("name") || "Learning Resource";
  const moduleId = params.get("moduleId") || "";

  const returnToModule = moduleId ? `/student/modules/${moduleId}` : "/student/modules";

  return (
    <div className="space-y-4">
      <PageBreadcrumb
        items={[
          { label: "Soft Skills Modules", to: "/student/modules" },
          ...(moduleId ? [{ label: "Module", to: returnToModule }] : []),
          { label: fileName },
        ]}
        backTo={returnToModule}
        backLabel={moduleId ? "Back to Module" : "Back to Modules"}
      />

      <Card className="p-4 flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-2">
          <FileText className="h-5 w-5 text-violet-600 dark:text-cyan-400" />
          <h2 className="text-base font-bold text-slate-900 dark:text-white">{fileName}</h2>
        </div>
        {fileUrl && (
          <a href={fileUrl} download={fileName}>
            <Button size="sm">
              <Download className="h-4 w-4" /> Download File
            </Button>
          </a>
        )}
      </Card>

      <Card className="overflow-hidden p-2">
        {fileUrl ? (
          <iframe title={fileName} src={fileUrl} className="h-[75vh] w-full rounded-xl border-0 bg-white" />
        ) : (
          <p className="p-8 text-center text-sm text-slate-500">No file URL provided.</p>
        )}
      </Card>
    </div>
  );
}
