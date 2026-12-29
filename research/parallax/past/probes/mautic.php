<?php
// Pin EventLogger.php as documented. Doubles for collections, DB and services.
namespace Doctrine\Common\Collections {
    interface Collection {}
    class ArrayCollection extends \ArrayObject implements Collection {
        function add($x) { $this[] = $x; }
        function set($k, $x) { $this[$k] = $x; }
        function clear() { $this->exchangeArray([]); }
        function removeElement($x) {
            $k = array_search($x, $this->getArrayCopy(), true);
            if ($k !== false) unset($this[$k]);
        }
        function getIterator(): \Iterator { return new \ArrayIterator($this->getArrayCopy()); }
        function isEmpty() { return !$this->count(); }
        function getValues() { return array_values($this->getArrayCopy()); }
    }
}
namespace Doctrine\DBAL\Exception { class RetryableException extends \Exception {} }
namespace Mautic\CoreBundle\Helper {
    class IpLookupHelper {}
    class CoreParametersHelper { function get($key) { return true; } }
}
namespace Mautic\LeadBundle\Tracker { class ContactTracker {} }
namespace Psr\Log { class LoggerInterface { public $errors = []; function error($s) { $this->errors[] = $s; } } }
namespace Mautic\CampaignBundle\Model {
    class SummaryModel { public $ids = []; function updateSummary($logs) {
        $this->ids = array_map(fn($log) => $log->getId(), $logs);
    } }
}
namespace Mautic\CampaignBundle\Entity {
    class LeadRepository {}
    class LeadEventLog {
        function __construct(public int $id) {}
        function getLead() { return $this; }
        function getEvent() { return $this; }
        function getId() { return $this->id; }
    }
    class LeadEventLogRepository {
        public $calls = [];
        function __construct(public array $fail) {}
        function upsert($x) {
            $k = $x->getId();
            $this->calls[$k] = ($this->calls[$k] ?? 0) + 1;
            if ($this->calls[$k] <= ($this->fail[$k] ?? 0))
                throw new \Doctrine\DBAL\Exception\RetryableException();
        }
    }
}
namespace {
    use Doctrine\Common\Collections\ArrayCollection;
    use Mautic\CampaignBundle\Entity as E;
    use Mautic\CoreBundle\Helper as H;
    require $argv[1];
    $cases = 0;
    foreach ([1,3,19,20,21,40,41] as $n) {
        foreach (array_unique([1, min($n, 20), $n]) as $point) {
            foreach ([[], [$point=>1], [$point=>2], array_fill(1,$n,2),
                      [1=>2,$n=>1]] as $fail) {
                $repo = new E\LeadEventLogRepository($fail);
                $service = new Mautic\CampaignBundle\Executioner\Logger\EventLogger(
                    new H\IpLookupHelper, new Mautic\LeadBundle\Tracker\ContactTracker,
                    $repo, new E\LeadRepository, $summary = new Mautic\CampaignBundle\Model\SummaryModel,
                    new H\CoreParametersHelper, $logger = new Psr\Log\LoggerInterface);
                $logs = array_map(fn($i) => new E\LeadEventLog($i), range(1,$n));
                $contacts = new ArrayCollection($logs);
                $saved = $service->persistDecisionLogs(new ArrayCollection($logs),$contacts);
                $expected = array_values(array_filter(range(1,$n), fn($i) => ($fail[$i] ?? 0) < 2));
                foreach ([$saved->getValues(),$contacts->getValues()] as $set) {
                    $ids = array_map(fn($x) => $x->getId(), $set);
                    sort($ids);
                    if ($ids !== $expected) throw new Exception('wrong survivor set');
                }
                sort($summary->ids);
                if ($summary->ids !== $expected || count($logger->errors) !== $n-count($expected))
                    throw new Exception('bad summary or logging');
                foreach (range(1,$n) as $i)
                    if ($repo->calls[$i] !== (($fail[$i] ?? 0) ? 2 : 1)) throw new Exception('attempts');
                ++$cases;
            }
        }
    }
    echo "$cases decision-log checks passed\n";
}
